import asyncio

from alembic import context
from sqlalchemy import text
from sqlmodel import SQLModel

import app.models
from app.core.config import DATABASE_URL
from app.db.database import engine

config = context.config


def migrate(connection):
    context.configure(connection=connection, target_metadata=SQLModel.metadata)
    with context.begin_transaction():
        connection.execute(text("SELECT pg_advisory_xact_lock(76182001)"))
        context.run_migrations()


async def run_cli():
    try:
        async with engine.begin() as connection:
            await connection.run_sync(migrate)
    finally:
        await engine.dispose()


if context.is_offline_mode():
    context.configure(url=DATABASE_URL, target_metadata=SQLModel.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
elif config.attributes.get("connection") is not None:
    migrate(config.attributes["connection"])
else:
    asyncio.run(run_cli())
