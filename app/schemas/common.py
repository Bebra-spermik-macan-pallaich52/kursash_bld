from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field

DatabaseId = Annotated[int, Field(ge=1, le=2147483647, strict=True)]


class MediaRead(BaseModel):
    """Публичный контракт ответа MediaRead."""

    model_config = ConfigDict(from_attributes=True)
    url: str


class ErrorDetail(BaseModel):
    """Публичный контракт ответа ErrorDetail."""

    model_config = ConfigDict(from_attributes=True)
    field: str
    issue: str


class ErrorBody(BaseModel):
    """Публичный контракт ответа ErrorBody."""

    model_config = ConfigDict(from_attributes=True)
    code: str
    message: str
    details: list[ErrorDetail] = Field(default_factory=list)
    request_id: str


class ErrorResponse(BaseModel):
    """Публичный контракт ответа ErrorResponse."""

    model_config = ConfigDict(from_attributes=True)
    error: ErrorBody
