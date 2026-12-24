import asyncio
import inspect
from pathlib import Path
from time import perf_counter
import pytest
import schemathesis
from sqlalchemy import text
from fastapi.routing import APIRoute
from docx import Document
from app.main import app
from app.models import User
from app.core import report_utils
from app.schemas import ErrorResponse


@pytest.mark.asyncio
async def test_single_v1_contract_and_crud(client, admin, member, recipe):
    schema = schemathesis.openapi.from_dict(app.openapi())
    response = await client.get("/api/v1/recipes?page=1&page_size=1")
    schema["/api/v1/recipes"]["GET"].validate_response(response)
    assert response.json()["total"] == 1 and response.json()["pages"] == 1
    for path in ["/api/v1/recipes?page=0", "/api/v1/recipes/-1", "/api/v2/recipes"]:
        result = await client.get(path)
        assert result.status_code in [404, 422]
        ErrorResponse.model_validate(result.json())
        assert result.json()["error"]["request_id"] == result.headers["X-Request-ID"]
    for value in (0, -1, 2147483648):
        for url in (
            f"/api/v1/recipes?category_id={value}",
            f"/api/v1/ingredients/1/convert?quantity=1&from_unit_id={value}&to_unit_id=1",
            f"/api/v1/ingredients/1/convert?quantity=1&from_unit_id=1&to_unit_id={value}",
        ):
            assert (await client.get(url)).status_code == 422
    path = f"/api/v1/recipes/{recipe['id']}"
    assert (await client.delete(path)).status_code == 401
    assert (await client.delete(path, headers=member)).status_code == 403
    assert (await client.delete(path, headers=admin)).status_code == 204
    assert (await client.get(path)).status_code == 404
    assert all(
        inspect.iscoroutinefunction(route.endpoint)
        for route in app.routes
        if isinstance(route, APIRoute)
    )
    assert all("/v2" not in path for path in app.openapi()["paths"])


@pytest.mark.parametrize(
    "change",
    [
        {"password": "12345678"},
        {"password": "abcdefgh!"},
        {"password": "Abcdef123"},
        {"email": "wrong"},
        {"last_name": "123"},
        {"first_name": " "},
        {"role": "admin"},
    ],
)
@pytest.mark.asyncio
async def test_registration_rules(client, change):
    data = {
        "username": "new_user",
        "email": "new@example.com",
        "password": "Password123!",
        "last_name": "Иванов",
        "first_name": "Иван",
        "patronymic": "Иванович",
    }
    data.update(change)
    result = await client.post("/api/v1/auth/register", json=data)
    assert result.status_code == 422
    assert "Password123!" not in result.text
    ErrorResponse.model_validate(result.json())


@pytest.mark.asyncio
async def test_full_name_refresh_rotation_logout(client, member):
    profile = (await client.get("/api/v1/auth/me", headers=member)).json()
    assert profile["full_name"] == "Иванов Иван"
    assert "password_hash" not in profile
    assert (
        User(
            last_name="Иванов", first_name="Иван", patronymic="Иванович"
        ).get_full_name()
        == "Иванов Иван Иванович"
    )
    pair = (
        await client.post(
            "/api/v1/auth/login",
            json={"username": "test_member", "password": "Password123!"},
        )
    ).json()
    refreshed = await client.post(
        "/api/v1/auth/refresh", json={"refresh_token": pair["refresh_token"]}
    )
    assert refreshed.status_code == 200
    assert (
        await client.post(
            "/api/v1/auth/refresh", json={"refresh_token": pair["refresh_token"]}
        )
    ).status_code == 401
    refresh = refreshed.json()["refresh_token"]
    assert (
        await client.post("/api/v1/auth/logout", json={"refresh_token": refresh})
    ).status_code == 204
    assert (
        await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    ).status_code == 401


@pytest.mark.asyncio
async def test_database_does_not_block_event_loop(db):
    assert db.bind.dialect.driver == "asyncpg"
    beats = []

    async def heartbeat():
        for _ in range(10):
            await asyncio.sleep(0.01)
            beats.append(perf_counter())

    start = perf_counter()
    await asyncio.gather(db.execute(text("SELECT pg_sleep(0.2)")), heartbeat())
    assert len(beats) == 10
    assert beats[4] - start < 0.2


@pytest.mark.asyncio
async def test_report_and_swagger(client, admin, tmp_path, monkeypatch):
    monkeypatch.setattr(report_utils, "REPORT_DIR", tmp_path)
    import app.main

    monkeypatch.setattr(app.main, "REPORT_DIR", tmp_path)
    assert (await client.get("/api/v1/reports/project.docx")).status_code == 401
    response = await client.get("/api/v1/reports/project.docx", headers=admin)
    assert response.status_code == 200
    assert (tmp_path / "word_report.docx").exists()
    from io import BytesIO

    assert "API v1" in Document(BytesIO(response.content)).paragraphs[0].text
    docs = await client.get("/api/v1/docs")
    assert docs.status_code == 200 and "/api/v1/openapi.json" in docs.text


@pytest.mark.asyncio
async def test_password_spaces_are_not_silently_removed(client, member):
    response = await client.post(
        "/api/v1/auth/login",
        json={"username": "test_member", "password": " Password123! "},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_invalid_update_keeps_original_recipe(client, admin, recipe, payload):
    path = "/api/v1/recipes/" + str(recipe["id"])
    before = (await client.get(path)).json()
    payload["steps"][0]["predecessors"] = [2]
    assert (await client.put(path, json=payload, headers=admin)).status_code == 422
    assert (await client.get(path)).json() == before
    for change in (
        {"category_ids": [0]},
        {"ingredients": [dict(payload["ingredients"][0], ingredient_id=2147483648)]},
        {"photos": ["/media/missing.jpg"]},
        {"photos": ["/media/../test.jpg"]},
        {"steps": [dict(payload["steps"][0], predecessors=[], photos=["/media/missing.jpg"])]}
    ):
        assert (await client.patch(path, json=change, headers=admin)).status_code == 422
    assert (await client.get(path)).json() == before
