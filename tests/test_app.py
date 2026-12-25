"""Tests for the generated application."""

from fastapi.testclient import TestClient

from booksapi.main import app


def test_root_endpoint_returns_welcome_message():
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to PyNest!",
        "application": "booksapi",
    }


def test_users_routes_use_the_users_service():
    with TestClient(app) as client:
        created = client.post("/users/", json={"name": "Ada"})
        listed = client.get("/users/")

    assert created.status_code == 200
    assert created.json() == {"name": "Ada", "id": 1}
    assert listed.json() == [{"name": "Ada", "id": 1}]


def test_products_route_returns_sample_products():
    with TestClient(app) as client:
        response = client.get("/products/")

    assert response.status_code == 200
    assert response.json() == [{"id": 1, "name": "Sample product"}]
