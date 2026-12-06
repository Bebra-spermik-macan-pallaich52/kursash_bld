import logging, re
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class Credentials(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=False, allow_inf_nan=False
    )
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=8, max_length=128)


class Registration(BaseModel):
    """Поля регистрации; клиент не может назначить себе роль."""

    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=3, max_length=80, pattern="^[a-zA-Z0-9_]+$")
    email: EmailStr = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)
    last_name: str = Field(min_length=1, max_length=50, pattern="^[А-Яа-яЁё -]+$")
    first_name: str = Field(min_length=1, max_length=50, pattern="^[А-Яа-яЁё -]+$")
    patronymic: str = Field(default="", max_length=60, pattern="^[А-Яа-яЁё -]*$")

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        """Выполняет операцию check_password; ошибки передаёт вызывающему слою."""
        try:
            if not (
                re.search("[A-Za-z]", value)
                and re.search("[0-9]", value)
                and re.search("[^A-Za-z0-9\\s]", value)
            ):
                raise ValueError("Нужны латинская буква, цифра и специальный символ")
            return value
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция check_password завершилась ошибкой"
            )
            raise

    @field_validator("last_name", "first_name", "patronymic", mode="before")
    @classmethod
    def normalize_name(cls, value):
        """Выполняет операцию normalize_name; ошибки передаёт вызывающему слою."""
        try:
            return " ".join(value.split()) if isinstance(value, str) else value
        except Exception:
            logging.getLogger(__name__).debug(
                "Операция normalize_name завершилась ошибкой"
            )
            raise


class Refresh(BaseModel):
    """Проверяет поля входного запроса."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    refresh_token: str


class UserRead(BaseModel):
    """Публичный контракт ответа UserRead."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: str
    role: str
    last_name: str
    first_name: str
    patronymic: str
    full_name: str


class TokenPair(BaseModel):
    """Публичный контракт ответа TokenPair."""

    model_config = ConfigDict(from_attributes=True)
    access_token: str
    refresh_token: str
    token_type: str
    user: UserRead
