"""OpenAPI contract checks for the Books API reference app."""

from fastapi.testclient import TestClient

from booksapi.main import app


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
    with TestClient(app) as client:
        response = client.get(
            "/books/",
            headers={"Authorization": "Bearer invalid"},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired access token."
