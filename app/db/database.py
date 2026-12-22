"""Асинхронное подключение и создание таблиц SQLModel."""

import logging
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from alembic import command
from alembic.config import Config

from app.core.config import DATABASE_URL, ROOT

engine = create_async_engine(DATABASE_URL, pool_pre_ping=True)
async_session = async_sessionmaker(engine, expire_on_commit=False)


def apply_migrations(connection):
    config = Config(str(ROOT / "alembic.ini"))
    config.attributes["connection"] = connection
    command.upgrade(config, "head")


async def init_db():
    """Применяет миграции Alembic в транзакции PostgreSQL."""
    try:
        async with engine.begin() as connection:
            await connection.run_sync(apply_migrations)
    except Exception:
        logging.getLogger(__name__).debug("Операция init_db завершилась ошибкой")
        raise


async def close_db():
    """Закрывает пул соединений."""
    try:
        await engine.dispose()
    except Exception:
        logging.getLogger(__name__).debug("Операция close_db завершилась ошибкой")
        raise
