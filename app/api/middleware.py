"""Добавляет идентификатор запроса и пишет краткую строку в журнал."""

import logging
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request

logger = logging.getLogger(__name__)


def install_middleware(app: FastAPI) -> None:
    try:

        @app.middleware("http")
        async def request_context(request: Request, call_next):
            started = perf_counter()
            request_id = str(uuid4())
            request.state.request_id = request_id
            try:
                response = await call_next(request)
                response.headers["X-Request-ID"] = request_id
            except Exception:
                logger.error(
                    "%s %s [%s] 500", request.method, request.url.path, request_id
                )
                raise
            logger.info(
                "%s %s [%s] %d %.1f ms",
                request.method,
                request.url.path,
                request_id,
                response.status_code,
                (perf_counter() - started) * 1000,
            )
            return response

    except Exception:
        logger.error("Не удалось подключить журнал запросов")
        raise
