"""Сбой PostgreSQL не должен превращаться в успех или раскрывать SQL."""

from unittest.mock import AsyncMock, Mock
from httpx import AsyncClient, ASGITransport
from sqlalchemy.exc import OperationalError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
import pytest
from app.main import app
from app.db.session import get_session
from app.core.dependencies import current_user, admin_user
from app.core.security import create_token
from app.models import User

RECIPE = {
    "title": "Рецепт",
    "servings": 1,
    "ingredients": [{"ingredient_id": 1, "quantity": 10, "unit_id": 1}],
    "steps": [{"position": 1, "action": "Смешать", "duration_minutes": 1}],
}
CASES = [
    ("GET", "/units", None, 503),
    ("POST", "/units", {"name": "Грамм", "symbol": "г"}, 409),
    ("POST", "/categories", {"name": "Суп"}, 409),
    ("PATCH", "/categories/1", {"name": "Суп"}, 503),
    ("DELETE", "/categories/1", None, 409),
    ("POST", "/ingredients", {"name": "Мука", "base_unit_id": 1}, 409),
    ("PUT", "/ingredients/1", {"name": "Мука", "base_unit_id": 1}, 503),
    ("DELETE", "/ingredients/1", None, 409),
    ("POST", "/ingredients/1/conversions", {"unit_id": 2, "factor": 25}, 409),
    ("POST", "/ingredients/1/prices", {"unit_id": 1, "quantity": 100, "amount": 10}, 503),
    ("GET", "/recipes", None, 503),
    ("POST", "/recipes", RECIPE, 409),
    ("PUT", "/recipes/1", RECIPE, 503),
    ("PATCH", "/recipes/1", {"title": "Новое"}, 409),
    ("DELETE", "/recipes/1", None, 503),
    ("POST", "/recipes/1/reviews", {"text": "Текст", "rating": 5}, 409),
    ("POST", "/reviews/1/moderate", {"status": "approved"}, 503),
    ("POST", "/recipes/1/stories", {"text": "История"}, 500),
    ("GET", "/recipes/1/export.docx", None, 503),
    (
        "POST",
        "/auth/register",
        {
            "username": "sample",
            "email": "s@example.com",
            "password": "Password123!",
            "last_name": "Иванов",
            "first_name": "Иван",
        }, 409),
    ("POST", "/auth/refresh", {"refresh_token": create_token(1, "refresh")}, 500),
]


@pytest.mark.parametrize("method,path,data,status", CASES)
@pytest.mark.asyncio
async def test_failure_rolls_back_and_hides_details(method, path, data, status):
    secret = "private_sql_details_password"
    exc = (
        OperationalError("SELECT secret", {}, Exception(secret))
        if status == 503
        else (
            IntegrityError("INSERT secret", {}, Exception(secret))
            if status == 409
            else RuntimeError(secret)
        )
    )
    session = Mock(spec=AsyncSession)
    for name in [
        "get",
        "scalar",
        "scalars",
        "execute",
        "commit",
        "flush",
        "refresh",
        "delete",
    ]:
        setattr(session, name, AsyncMock(side_effect=exc))
    session.add = Mock(side_effect=exc)
    session.rollback = AsyncMock()

    async def database():
        try:
            yield session
        except Exception:
            await session.rollback()
            raise

    async def user():
        return User(
            id=1,
            username="admin",
            email="a@example.com",
            password_hash="hash",
            role="admin",
        )

    app.dependency_overrides.update(
        {get_session: database, current_user: user, admin_user: user}
    )
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app, raise_app_exceptions=False),
            base_url="http://test",
        ) as client:
            response = await client.request(method, "/api/v1" + path, json=data)
        assert response.status_code == status, response.text
        assert secret not in response.text and "SELECT secret" not in response.text
        assert "INSERT secret" not in response.text
        assert response.json()["error"]["request_id"]
        session.rollback.assert_awaited()
    finally:
        app.dependency_overrides.clear()
