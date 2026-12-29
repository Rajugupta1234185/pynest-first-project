"""MongoDB persistence for user-owned books."""

import re
from typing import Any

from bson import ObjectId
from pynest import Injectable


@Injectable()
class BookRepository:
    def __init__(self, client: Any):
        self.collection = client["app"]["books"]

    @staticmethod
    def _serialize(book: dict | None) -> dict | None:
        if book is None:
            return None
        result = dict(book)
        result["id"] = str(result.pop("_id"))
        result.pop("user_id", None)
        return result

    @staticmethod
    def _filter(user_id: str, *, query: str | None, status: str | None) -> dict:
        filters: dict = {"user_id": user_id}
        if status:
            filters["status"] = status
        if query:
            pattern = re.escape(query.strip())
            filters["$or"] = [
                {"title": {"$regex": pattern, "$options": "i"}},
                {"author": {"$regex": pattern, "$options": "i"}},
                {"tags": {"$regex": pattern, "$options": "i"}},
            ]
        return filters

    async def create(self, book_data: dict) -> dict:
        result = await self.collection.insert_one(book_data)
        book = await self.collection.find_one(
            {"_id": result.inserted_id, "user_id": book_data["user_id"]}
        )
        return self._serialize(book)

    async def list_for_user(
        self,
        user_id: str,
        *,
        skip: int,
        limit: int,
        query: str | None = None,
        status: str | None = None,
    ) -> list[dict]:
        cursor = (
            self.collection.find(
                self._filter(user_id, query=query, status=status)
            )
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )
        books = await cursor.to_list(length=limit)
        return [self._serialize(book) for book in books]

    async def count_for_user(
        self,
        user_id: str,
        *,
        query: str | None = None,
        status: str | None = None,
    ) -> int:
        return await self.collection.count_documents(
            self._filter(user_id, query=query, status=status)
        )

    async def count_by_status(self, user_id: str) -> dict[str, int]:
        counts = {"want_to_read": 0, "reading": 0, "finished": 0}
        for status in counts:
            counts[status] = await self.collection.count_documents(
                {"user_id": user_id, "status": status}
            )
        return counts

    async def find_owned(self, user_id: str, book_id: str) -> dict | None:
        if not ObjectId.is_valid(book_id):
            return None
        book = await self.collection.find_one(
            {"_id": ObjectId(book_id), "user_id": user_id}
        )
        return self._serialize(book)

    async def update_owned(
        self,
        user_id: str,
        book_id: str,
        changes: dict,
    ) -> dict | None:
        if not ObjectId.is_valid(book_id):
            return None
        await self.collection.update_one(
            {"_id": ObjectId(book_id), "user_id": user_id},
            {"$set": changes},
        )
        return await self.find_owned(user_id, book_id)

    async def delete_owned(self, user_id: str, book_id: str) -> bool:
        if not ObjectId.is_valid(book_id):
            return False
        result = await self.collection.delete_one(
            {"_id": ObjectId(book_id), "user_id": user_id}
        )
        return result.deleted_count > 0
