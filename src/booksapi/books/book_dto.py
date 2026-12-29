"""Request and response schemas for personal books."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class BookStatus(str, Enum):
    WANT_TO_READ = "want_to_read"
    READING = "reading"
    FINISHED = "finished"


class CreateBookDTO(BaseModel):
    title: str = Field(min_length=1, max_length=200, examples=["Dune"])
    author: str = Field(min_length=1, max_length=160, examples=["Frank Herbert"])
    description: str | None = Field(default=None, max_length=4000)
    isbn: str | None = Field(default=None, max_length=32)
    tags: list[str] = Field(default_factory=list, max_length=20)
    status: BookStatus = BookStatus.WANT_TO_READ
    rating: int | None = Field(default=None, ge=1, le=5)


class UpdateBookDTO(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    author: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=4000)
    isbn: str | None = Field(default=None, max_length=32)
    tags: list[str] | None = Field(default=None, max_length=20)
    status: BookStatus | None = None
    rating: int | None = Field(default=None, ge=1, le=5)


class BookResponseDTO(BaseModel):
    id: str
    title: str
    author: str
    description: str | None
    isbn: str | None
    tags: list[str]
    status: BookStatus
    rating: int | None
    created_at: datetime
    updated_at: datetime


class BookListResponseDTO(BaseModel):
    items: list[BookResponseDTO]
    total: int
    skip: int
    limit: int


class BookStatsResponseDTO(BaseModel):
    total: int
    want_to_read: int
    reading: int
    finished: int
