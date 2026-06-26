from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config.config import settings


def create_engine(database_url: str | None = None) -> AsyncEngine:
    return create_async_engine(
        database_url or settings.database.DATABASE_URL,
        echo=settings.database.ECHO_SQL,
        pool_pre_ping=True,
    )


def create_session_factory(
    session_engine: AsyncEngine | None = None,
) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(session_engine or engine, expire_on_commit=False)


engine = create_engine()
SessionLocal = create_session_factory(engine)


async def get_db() -> AsyncGenerator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
