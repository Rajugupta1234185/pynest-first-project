from pydantic import BaseModel, Field


class RefreshTokenDTO(BaseModel):
    refresh_token: str = Field(min_length=1)
