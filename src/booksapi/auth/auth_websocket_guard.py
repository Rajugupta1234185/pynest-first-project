from fastapi import HTTPException
from pynest import CanActivate

from .auth_service import AuthService


class AuthWebSocketGuard(CanActivate):
    """Validate the access token before the /auth socket is accepted."""

    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service

    async def can_activate(self, context) -> bool:
        websocket = context.switch_to_websocket().get_client()
        authorization = websocket.headers.get("authorization", "")
        scheme, _, credential = authorization.partition(" ")

        if scheme.lower() == "bearer" and credential.strip():
            token = credential.strip()
        else:
            token = websocket.cookies.get("access_token")

        if not token:
            token = websocket.query_params.get("access_token")

        if not token:
            # Accept the header-style key used by some browser WebSocket
            # clients as a query fallback. It is still validated below.
            query_authorization = (
                websocket.query_params.get("Authorization")
                or websocket.query_params.get("authorization")
                or ""
            )
            query_scheme, separator, query_credential = (
                query_authorization.partition(" ")
            )
            token = (
                query_credential.strip()
                if separator and query_scheme.lower() == "bearer"
                else query_authorization.strip()
            )

        if not token:
            return False

        try:
            user = await self.auth_service.authenticate_access_token(token)
        except HTTPException:
            return False

        websocket.scope["booksapi.authenticated_user_id"] = str(
            user.get("_id", user.get("id", ""))
        )
        return bool(websocket.scope["booksapi.authenticated_user_id"])
