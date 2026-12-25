
from typing import Any

from bson import ObjectId
from pynest import Injectable


@Injectable()
class UserRepository:
    def __init__(self, database: Any):
        self.database = database
        self.collection = database["users"]

        print("DATABASE NAME:", database.name)

    @staticmethod
    def _serialize(user: dict | None) -> dict | None:
        if user is None:
            return None

        user["_id"] = str(user["_id"])
        return user

    async def create(self, user_data: dict) -> dict:
        result = await self.collection.insert_one(user_data)

        user = await self.collection.find_one(
            {"_id": result.inserted_id}
        )

        return self._serialize(user)

    async def find_by_id(self, user_id: str) -> dict | None:
        if not ObjectId.is_valid(user_id):
            return None

        user = await self.collection.find_one(
            {"_id": ObjectId(user_id)}
        )

        return self._serialize(user)

    async def find_by_email(self, email: str) -> dict | None:
        user = await self.collection.find_one(
            {"email": email.lower()}
        )

        return self._serialize(user)

    async def find_all(self, limit: int = 100) -> list[dict]:
        cursor = self.collection.find({}).limit(limit)

        users = await cursor.to_list(length=limit)

        return [
            self._serialize(user)
            for user in users
        ]

    async def update(
        self,
        user_id: str,
        update_data: dict,
    ) -> dict | None:
        if not ObjectId.is_valid(user_id):
            return None

        await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data},
        )

        user = await self.collection.find_one(
            {"_id": ObjectId(user_id)}
        )

        return self._serialize(user)

    async def delete(self, user_id: str) -> bool:
        if not ObjectId.is_valid(user_id):
            return False

        result = await self.collection.delete_one(
            {"_id": ObjectId(user_id)}
        )

        return result.deleted_count > 0
