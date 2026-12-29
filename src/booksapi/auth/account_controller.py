"""Authenticated account profile endpoints."""

from fastapi import HTTPException
from pynest import (
    ApiBearerAuth,
    ApiOperation,
    ApiResponse,
    ApiTags,
    Controller,
    CurrentUser,
    Get,
    Patch,
    UseGuards,
)

from ..users.users_service import UserService
from .dto.update_profile_dto import UpdateProfileDTO
from .jwt_auth_guard import JwtAuthGuard


@Controller("/users/me")
@ApiTags("Account")
@ApiBearerAuth(description="Use the access_token returned by /auth/login.")
@UseGuards(JwtAuthGuard)
class AccountController:
    """Read and update the profile for the authenticated user."""

    def __init__(self, user_service: UserService):
        self.user_service = user_service

    @Get("/")
    @ApiOperation(
        summary="Get my profile",
        description="Returns the profile for the bearer-token user.",
    )
    @ApiResponse(200, description="The authenticated user's profile.")
    @ApiResponse(401, description="The access token is missing or invalid.")
    async def get_profile(self, current_user=CurrentUser()):
        user_id = str(current_user.get("_id", current_user.get("id", "")))
        user = await self.user_service.get_user_by_id(user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found.")
        return self._public_user(user)

    @Patch("/")
    @ApiOperation(
        summary="Update my profile",
        description="Updates the display name for the authenticated user.",
    )
    @ApiResponse(200, description="The updated profile.")
    @ApiResponse(401, description="The access token is missing or invalid.")
    @ApiResponse(422, description="The profile data is invalid.")
    async def update_profile(
        self,
        body: UpdateProfileDTO,
        current_user=CurrentUser(),
    ):
        user_id = str(current_user.get("_id", current_user.get("id", "")))
        user = await self.user_service.update_user(
            user_id,
            {"name": body.name},
        )
        if user is None:
            raise HTTPException(status_code=404, detail="User not found.")
        return self._public_user(user)

    @staticmethod
    def _public_user(user: dict) -> dict:
        return {
            "id": str(user.get("_id", user.get("id", ""))),
            "name": user["name"],
            "email": user["email"],
            "is_active": user.get("is_active", True),
            "is_verified": user.get("is_verified", False),
            "created_at": user.get("created_at"),
            "updated_at": user.get("updated_at"),
        }
