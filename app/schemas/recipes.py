from .catalog import CategoryRead
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
from .common import DatabaseId


class Portion(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    ingredient_id: DatabaseId
    quantity: Decimal = Field(gt=0, max_digits=20, decimal_places=6)
    unit_id: DatabaseId
    optional: bool = False


class StepWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    position: int = Field(gt=0, le=10000)
    action: str = Field(min_length=1, max_length=5000)
    duration_minutes: Decimal = Field(ge=0, le=100000, decimal_places=3)
    predecessors: list[DatabaseId] = Field(default_factory=list)
    ingredients: list[Portion] = Field(default_factory=list)
    photos: list[str] = Field(default_factory=list)


class RecipeWrite(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=20000)
    servings: int = Field(gt=0, le=10000)
    category_ids: list[DatabaseId] = Field(default_factory=list)
    ingredients: list[Portion] = Field(min_length=1, max_length=100)
    steps: list[StepWrite] = Field(min_length=1, max_length=100)
    photos: list[str] = Field(default_factory=list)


class RecipePatch(BaseModel):
    """Только переданные поля заменяют значения существующего рецепта."""

    model_config = ConfigDict(extra="forbid")
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=20000)
    servings: int | None = Field(default=None, gt=0, le=10000)
    category_ids: list[DatabaseId] | None = None
    ingredients: list[Portion] | None = Field(default=None, min_length=1)
    steps: list[StepWrite] | None = Field(default=None, min_length=1, max_length=100)
    photos: list[str] | None = None


class PortionRead(BaseModel):
    """Публичный контракт ответа PortionRead."""

    model_config = ConfigDict(from_attributes=True)
    ingredient_id: int
    quantity: Decimal
    unit_id: int
    ingredient_name: str
    unit_name: str
    optional: bool = False


class InheritedRead(BaseModel):
    """Публичный контракт ответа InheritedRead."""

    model_config = ConfigDict(from_attributes=True)
    ingredient_id: int
    ingredient_name: str
    quantity: Decimal
    unit_name: str


class StepRead(BaseModel):
    """Публичный контракт ответа StepRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    position: int
    action: str
    duration_minutes: Decimal
    predecessors: list[int]
    ingredients: list[PortionRead]
    inherited_ingredients: list[InheritedRead]
    photos: list[str]


class RecipeRead(BaseModel):
    """Публичный контракт ответа RecipeRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    servings: int
    created_at: datetime
    category_ids: list[int]
    categories: list[CategoryRead]
    ingredients: list[PortionRead]
    steps: list[StepRead]
    photos: list[str]
    cooking_minutes: Decimal
    estimated_cost: Decimal
    mandatory_cost: Decimal
    cost_complete: bool
    missing_prices: list[str]


class RecipePage(BaseModel):
    """Публичный контракт ответа RecipePage."""

    model_config = ConfigDict(from_attributes=True)
    items: list[RecipeRead]
    total: int
    page: int
    page_size: int
    pages: int
