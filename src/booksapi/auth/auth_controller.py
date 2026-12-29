from pynest import (
    ApiOperation,
    ApiResponse,
    ApiTags,
    Controller,
    HttpCode,
    Post,
    Throttle,
)

from .dto.create_user_dto import CreateUserDTO
from .dto.login_dto import LoginDTO
from .dto.refresh_token_dto import RefreshTokenDTO

from .auth_service import AuthService


@Controller("/auth")
@ApiTags("Authentication")
class AuthController:
    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service

    @Post("/register")
    @HttpCode(201)
    @ApiOperation(
        summary="Register an account",
        description="Creates an account and returns its first token pair.",
    )
    @ApiResponse(201, description="Account created and tokens issued.")
    @ApiResponse(409, description="An account already uses this email.")
    @ApiResponse(422, description="The registration data is invalid.")
    async def register(self, body: CreateUserDTO):
        return await self.auth_service.register(body)

    @Post("/login")
    @Throttle(limit=5, ttl=60, name="auth-login")
    @ApiOperation(
        summary="Sign in",
        description="Returns a short-lived access token and a refresh token.",
    )
    @ApiResponse(200, description="Credentials accepted and tokens issued.")
    @ApiResponse(401, description="Email or password is incorrect.")
    @ApiResponse(429, description="The sign-in rate limit was exceeded.")
    async def login(self, body: LoginDTO):
        return await self.auth_service.login(body)

    @Post("/refresh")
    @Throttle(limit=10, ttl=60, name="auth-refresh")
    @ApiOperation(
        summary="Refresh tokens",
        description="Rotates a valid refresh token and returns a new token pair.",
    )
    @ApiResponse(200, description="Tokens refreshed.")
    @ApiResponse(401, description="The refresh token is invalid or expired.")
    async def refresh(self, body: RefreshTokenDTO):
        return await self.auth_service.refresh_tokens(body)
