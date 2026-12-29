"""OpenAPI contract checks for the Books API reference app."""

from fastapi.testclient import TestClient
from pynest import Container, create_fastapi_app

from booksapi.app_module import AppModule
from booksapi.main import app


def create_test_app():
    """Use a fresh container for each lifespan-based integration test."""
    return create_fastapi_app(Container(), modules=(AppModule,))


def test_openapi_has_named_api_tags_and_descriptions():
    schema = app.openapi()

    assert schema["info"]["title"] == "Books API"
    tags = {tag["name"]: tag["description"] for tag in schema["tags"]}
    assert {"Authentication", "Account", "Books", "Health"} <= tags.keys()
    assert tags["Books"]


def test_openapi_documents_books_workflows_and_bearer_auth():
    paths = app.openapi()["paths"]

    assert "/books/" in paths
    assert "/books/{book_id}" in paths
    assert "/books/stats/summary" in paths
    assert paths["/books/"]["get"]["tags"] == ["Books"]
    assert paths["/books/"]["get"]["security"] == [{"BearerAuth": []}]
    assert "status" in {
        parameter["name"]
        for parameter in paths["/books/"]["get"]["parameters"]
    }


def test_openapi_documents_auth_account_and_health_routes():
    paths = app.openapi()["paths"]

    assert "/auth/register" in paths
    assert "/auth/login" in paths
    assert "/auth/refresh" in paths
    assert "/users/me/" in paths
    assert "/health/db" in paths
    assert paths["/users/me/"]["get"]["tags"] == ["Account"]
    assert paths["/health/db"]["get"]["tags"] == ["Health"]


def test_books_guard_resolves_auth_service_from_auth_module():
    with TestClient(create_test_app()) as client:
        response = client.get(
            "/books/",
            headers={"Authorization": "Bearer invalid"},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired access token."


def test_websocket_playground_lists_the_booksapi_gateways():
    with TestClient(create_test_app()) as client:
        page = client.get("/websocket/")
        metadata = client.get("/websocket/api/gateways")

    assert page.status_code == 200
    assert "PyNest WebSocket Playground" in page.text
    assert metadata.json() == {
        "gateways": [
            {"path": "/auth", "events": ["ping", "send_message"]},
            {
                "path": "/chat",
                "events": [
                    "join_room",
                    "leave_room",
                    "list_rooms",
                    "send_message",
                    "typing",
                ],
            },
        ]
    }


def test_chat_gateway_uses_the_existing_playground_message_envelope():
    with TestClient(create_test_app()) as client:
        with client.websocket_connect("/chat") as websocket:
            websocket.send_json(
                {
                    "event": "join_room",
                    "data": {"room": "playground-test"},
                }
            )
            joined = websocket.receive_json()

            websocket.send_json({"event": "list_rooms", "data": {}})
            rooms = websocket.receive_json()

            websocket.send_json(
                {
                    "event": "typing",
                    "data": {"room": "playground-test", "is_typing": True},
                }
            )
            typing = websocket.receive_json()
            typing_acknowledgement = websocket.receive_json()

            websocket.send_json(
                {
                    "event": "send_message",
                    "data": {
                        "room": "playground-test",
                        "message": "Hello from the playground",
                    },
                }
            )
            broadcast = websocket.receive_json()
            acknowledgement = websocket.receive_json()

            websocket.send_json(
                {
                    "event": "leave_room",
                    "data": {"room": "playground-test"},
                }
            )
            left = websocket.receive_json()

    assert joined == {
        "event": "room.joined",
        "data": {"room": "playground-test"},
    }
    assert rooms == {
        "event": "chat.rooms",
        "data": {"rooms": ["playground-test"]},
    }
    assert typing == {
        "event": "chat.typing",
        "data": {"room": "playground-test", "is_typing": True},
    }
    assert typing_acknowledgement == {
        "event": "chat.typing.sent",
        "data": {
            "room": "playground-test",
            "is_typing": True,
            "delivered": 1,
        },
    }
    assert broadcast == {
        "event": "chat.message",
        "data": {"message": "Hello from the playground"},
    }
    assert acknowledgement == {
        "event": "chat.message.sent",
        "data": {"room": "playground-test", "delivered": 1},
    }
    assert left == {
        "event": "room.left",
        "data": {"room": "playground-test"},
    }
