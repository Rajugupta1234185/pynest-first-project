"""Book-library rules and ownership checks."""

from datetime import datetime, timezone

from fastapi import HTTPException
from pynest import Injectable

from .book_dto import BookStatus, CreateBookDTO, UpdateBookDTO
from .books_repository import BookRepository


@Injectable()
class BookService:
    def __init__(self, book_repository: BookRepository):
        self.book_repository = book_repository

    async def create(self, user_id: str, body: CreateBookDTO) -> dict:
        now = datetime.now(timezone.utc)
        data = body.model_dump(mode="json")
        data.update(
            {
                "user_id": user_id,
                "created_at": now,
                "updated_at": now,
            }
        )
        return await self.book_repository.create(data)

    async def list_for_user(
        self,
        user_id: str,
        *,
        skip: int,
        limit: int,
        query: str | None = None,
        status: BookStatus | None = None,
    ) -> dict:
        if skip < 0:
            raise HTTPException(status_code=422, detail="skip cannot be negative.")
        if not 1 <= limit <= 100:
            raise HTTPException(
                status_code=422,
                detail="limit must be between 1 and 100.",
            )
        status_value = status.value if status is not None else None
        items = await self.book_repository.list_for_user(
            user_id,
            skip=skip,
            limit=limit,
            query=query,
            status=status_value,
        )
        total = await self.book_repository.count_for_user(
            user_id,
            query=query,
            status=status_value,
        )
        return {"items": items, "total": total, "skip": skip, "limit": limit}

    async def stats_for_user(self, user_id: str) -> dict:
        counts = await self.book_repository.count_by_status(user_id)
        return {"total": sum(counts.values()), **counts}

    async def get_owned(self, user_id: str, book_id: str) -> dict:
        book = await self.book_repository.find_owned(user_id, book_id)
        if book is None:
            raise HTTPException(status_code=404, detail="Book not found.")
        return book

    async def update_owned(
        self,
        user_id: str,
        book_id: str,
        body: UpdateBookDTO,
    ) -> dict:
        changes = body.model_dump(mode="json", exclude_unset=True)
        if not changes:
            raise HTTPException(
                status_code=422,
                detail="Provide at least one field to update.",
            )
        for field in ("title", "author", "status"):
            if field in changes and changes[field] is None:
                raise HTTPException(
                    status_code=422,
                    detail=f"{field} cannot be null.",
                )
        changes["updated_at"] = datetime.now(timezone.utc)
        book = await self.book_repository.update_owned(user_id, book_id, changes)
        if book is None:
            raise HTTPException(status_code=404, detail="Book not found.")
        return book

    async def delete_owned(self, user_id: str, book_id: str) -> None:
        deleted = await self.book_repository.delete_owned(user_id, book_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Book not found.")
