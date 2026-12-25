
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserModel(BaseModel):
    id: str | None = Field(default=None, alias="_id")

    name: str = Field(min_length=2, max_length=100)
    email: EmailStr

    hashed_password: str

    is_active: bool = True
    is_verified: bool = False

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )
