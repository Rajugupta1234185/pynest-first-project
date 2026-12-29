from datetime import datetime, timezone

from pynest import Injectable
from .users_repository import UserRepository


@Injectable()
class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def create_user(self, user_data: dict) -> dict:
        email = user_data["email"].lower()

        existing_user = await self.user_repository.find_by_email(email)

        if existing_user:
            raise ValueError("User with this email already exists")

        now = datetime.now(timezone.utc)

        user_data["email"] = email
        user_data["created_at"] = now
        user_data["updated_at"] = now

        return await self.user_repository.create(user_data)

    async def get_user_by_id(self, user_id: str):
        return await self.user_repository.find_by_id(user_id)

    async def get_user_by_email(self, email: str):
        return await self.user_repository.find_by_email(email.lower())

    async def update_user(self, user_id: str, update_data: dict):
        changes = dict(update_data)
        changes["updated_at"] = datetime.now(timezone.utc)
        return await self.user_repository.update(user_id, changes)
