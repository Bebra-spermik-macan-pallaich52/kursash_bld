"""Асинхронное подключение и создание таблиц SQLModel."""

import logging
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlmodel import SQLModel

import app.models  # Регистрирует таблицы в метаданных.
from app.core.config import DATABASE_URL

engine = create_async_engine(DATABASE_URL, pool_pre_ping=True)
async_session = async_sessionmaker(engine, expire_on_commit=False)


async def init_db():
    """Создаёт недостающие таблицы в указанной базе."""
    try:
        async with engine.begin() as connection:
            await connection.run_sync(SQLModel.metadata.create_all)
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
