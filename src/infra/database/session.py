from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
)

from infra.database.engine import create_engine


def create_session_factory(
    engine: AsyncEngine | None = None,
) -> async_sessionmaker[AsyncSession]:
    resolved_engine = engine or create_engine()
    return async_sessionmaker(
        bind=resolved_engine,
        class_=AsyncSession,
    )
