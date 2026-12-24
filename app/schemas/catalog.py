from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
from .common import DatabaseId


class Named(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    name: str = Field(min_length=1, max_length=100)


class UnitWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    name: str = Field(min_length=1, max_length=80)
    symbol: str = Field(min_length=1, max_length=20)


class UnitRead(BaseModel):
    """Публичный контракт ответа UnitRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    symbol: str


class CategoryRead(BaseModel):
    """Публичный контракт ответа CategoryRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class ConversionWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    unit_id: DatabaseId
    factor: Decimal = Field(gt=0, max_digits=20, decimal_places=8)


class ConversionRead(BaseModel):
    """Публичный контракт ответа ConversionRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    ingredient_id: int
    unit_id: int
    factor: Decimal
    unit_name: str | None = None


class PriceWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    amount: Decimal = Field(ge=0, max_digits=20, decimal_places=6)
    quantity: Decimal = Field(gt=0, max_digits=20, decimal_places=6)
    unit_id: DatabaseId
    effective_at: datetime | None = None


class PriceRead(BaseModel):
    """Публичный контракт ответа PriceRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    ingredient_id: int
    unit_id: int
    amount: Decimal
    quantity: Decimal
    effective_at: datetime


class IngredientWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    name: str = Field(min_length=1, max_length=160)
    base_unit_id: DatabaseId
    image_url: str | None = None


class IngredientRead(BaseModel):
    """Публичный контракт ответа IngredientRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    base_unit_id: int
    image_url: str | None
    unit_name: str
    conversions: list[ConversionRead]
    prices: list[PriceRead]


class QuantityRead(BaseModel):
    """Публичный контракт ответа QuantityRead."""

    model_config = ConfigDict(from_attributes=True)
    quantity: Decimal
    unit_id: int
