from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ReviewWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    rating: int = Field(ge=0, le=10, strict=True)
    text: str = Field(min_length=1, max_length=5000)


class ReviewRead(BaseModel):
    """Публичный контракт ответа ReviewRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    recipe_id: int
    user_id: int
    rating: int
    text: str
    status: str
    created_at: datetime
    username: str | None = None
    recipe_title: str | None = None


class Moderation(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    status: str = Field(pattern="^(approved|rejected)$")


class StoryWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    text: str = Field(min_length=1, max_length=10000)
    photos: list[str] = Field(default_factory=list)


class StoryRead(BaseModel):
    """Публичный контракт ответа StoryRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    recipe_id: int
    user_id: int
    text: str
    created_at: datetime
    username: str | None = None
    photos: list[str]
