"""Unit tests for per-user book-library behavior."""

import asyncio

import pytest
from fastapi import HTTPException

from booksapi.books.book_dto import BookStatus, CreateBookDTO, UpdateBookDTO
from booksapi.books.books_service import BookService


class FakeBookRepository:
    def __init__(self):
        self.created = None
        self.list_args = None
        self.count_args = None
        self.updated = None
        self.deleted = False

    async def create(self, book_data):
        self.created = book_data
        return {"id": "book-1", **book_data}

    async def list_for_user(self, user_id, **kwargs):
        self.list_args = (user_id, kwargs)
        return [{"id": "book-1", "title": "Dune"}]

    async def count_for_user(self, user_id, **kwargs):
        self.count_args = (user_id, kwargs)
        return 1

    async def count_by_status(self, user_id):
        return {"want_to_read": 2, "reading": 1, "finished": 3}

    async def find_owned(self, user_id, book_id):
        if user_id == "owner-1" and book_id == "book-1":
            return {"id": book_id, "title": "Dune"}
        return None

    async def update_owned(self, user_id, book_id, changes):
        self.updated = (user_id, book_id, changes)
        return await self.find_owned(user_id, book_id)

    async def delete_owned(self, user_id, book_id):
        self.deleted = user_id == "owner-1" and book_id == "book-1"
        return self.deleted


def test_create_assigns_the_authenticated_owner_and_timestamps():
    repository = FakeBookRepository()
    service = BookService(repository)

    result = asyncio.run(
        service.create(
            "owner-1",
            CreateBookDTO(title="Dune", author="Frank Herbert"),
        )
    )

    assert result["id"] == "book-1"
    assert repository.created["user_id"] == "owner-1"
    assert repository.created["status"] == BookStatus.WANT_TO_READ.value
    assert repository.created["created_at"] == repository.created["updated_at"]


def test_list_scopes_results_and_counts_to_one_user():
    repository = FakeBookRepository()
    service = BookService(repository)

    result = asyncio.run(
        service.list_for_user(
            "owner-1",
            skip=10,
            limit=5,
            query="Dune",
            status=BookStatus.READING,
        )
    )

    assert result == {
        "items": [{"id": "book-1", "title": "Dune"}],
        "total": 1,
        "skip": 10,
        "limit": 5,
    }
    assert repository.list_args == (
        "owner-1",
        {"skip": 10, "limit": 5, "query": "Dune", "status": "reading"},
    )
    assert repository.count_args == (
        "owner-1",
        {"query": "Dune", "status": "reading"},
    )


def test_stats_are_derived_from_the_user_status_counts():
    result = asyncio.run(BookService(FakeBookRepository()).stats_for_user("owner-1"))

    assert result == {
        "total": 6,
        "want_to_read": 2,
        "reading": 1,
        "finished": 3,
    }


def test_other_users_cannot_read_or_delete_a_book():
    service = BookService(FakeBookRepository())

    with pytest.raises(HTTPException) as error:
        asyncio.run(service.get_owned("owner-2", "book-1"))
    assert error.value.status_code == 404

    with pytest.raises(HTTPException) as error:
        asyncio.run(service.delete_owned("owner-2", "book-1"))
    assert error.value.status_code == 404


def test_update_requires_a_field_and_updates_timestamp():
    repository = FakeBookRepository()
    service = BookService(repository)

    with pytest.raises(HTTPException) as error:
        asyncio.run(service.update_owned("owner-1", "book-1", UpdateBookDTO()))
    assert error.value.status_code == 422

    result = asyncio.run(
        service.update_owned(
            "owner-1",
            "book-1",
            UpdateBookDTO(status=BookStatus.FINISHED),
        )
    )
    assert result["id"] == "book-1"
    assert repository.updated[0:2] == ("owner-1", "book-1")
    assert repository.updated[2]["status"] == BookStatus.FINISHED.value
    assert "updated_at" in repository.updated[2]
