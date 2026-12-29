"""Authentication transport tests for browser WebSocket clients."""

import asyncio

from fastapi import HTTPException
import pytest

from booksapi.auth.auth_websocket_guard import AuthWebSocketGuard


class FakeWebSocket:
    def __init__(self, *, headers=None, cookies=None, query_params=None):
        self.headers = headers or {}
        self.cookies = cookies or {}
        self.query_params = query_params or {}
        self.scope = {}


class FakeContext:
    def __init__(self, websocket):
        self.websocket = websocket

    def switch_to_websocket(self):
        return self

    def get_client(self):
        return self.websocket


class FakeAuthService:
    async def authenticate_access_token(self, token):
        if token != "valid-access-token":
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"_id": "user-123"}


@pytest.mark.parametrize(
    "query_params",
    [
        {"access_token": "valid-access-token"},
        {"Authorization": "valid-access-token"},
        {"Authorization": "Bearer valid-access-token"},
        {"authorization": "Bearer valid-access-token"},
    ],
)
def test_query_access_token_is_validated_and_associated(query_params):
    websocket = FakeWebSocket(query_params=query_params)
    guard = AuthWebSocketGuard(FakeAuthService())

    allowed = asyncio.run(guard.can_activate(FakeContext(websocket)))

    assert allowed is True
    assert websocket.scope["booksapi.authenticated_user_id"] == "user-123"


def test_invalid_query_access_token_is_rejected():
    websocket = FakeWebSocket(query_params={"access_token": "invalid"})
    guard = AuthWebSocketGuard(FakeAuthService())

    allowed = asyncio.run(guard.can_activate(FakeContext(websocket)))

    assert allowed is False
    assert "booksapi.authenticated_user_id" not in websocket.scope
