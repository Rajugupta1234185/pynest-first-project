from pynest import Controller, Post

from .dto.create_user_dto import CreateUserDTO
from .dto.login_dto import LoginDTO
from .dto.refresh_token_dto import RefreshTokenDTO

from .auth_service import AuthService


@Controller("/auth")
class AuthController:
    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service

    @Post("/register")
    async def register(self, body: CreateUserDTO):
        return await self.auth_service.register(body)

    @Post("/login")
    async def login(self, body: LoginDTO):
        return await self.auth_service.login(body)

    @Post("/refresh")
    async def refresh(self, body: RefreshTokenDTO):
        return await self.auth_service.refresh_tokens(body)
