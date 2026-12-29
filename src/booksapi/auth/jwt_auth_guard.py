"""Authenticate HTTP requests with the Books API access token."""

from fastapi import HTTPException
from pynest import CanActivate

from .auth_service import AuthService


class JwtAuthGuard(CanActivate):
    """Validate a bearer access token and expose its user on request.state."""

    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service

    async def can_activate(self, context) -> bool:
        request = context.switch_to_http().get_request()
        authorization = request.headers.get("authorization", "")
        scheme, _, token = authorization.partition(" ")

        if scheme.lower() != "bearer" or not token.strip():
            raise HTTPException(
                status_code=401,
                detail="A bearer access token is required.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        try:
            user = await self.auth_service.authenticate_access_token(token.strip())
        except HTTPException as exc:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired access token.",
                headers={"WWW-Authenticate": "Bearer"},
            ) from exc

        request.state.user = user
        return True
