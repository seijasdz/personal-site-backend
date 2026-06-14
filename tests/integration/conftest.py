from collections.abc import AsyncIterator, Iterator

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession
from testcontainers.postgres import PostgresContainer

from infra.database.engine import create_engine
from infra.database.session import create_session_factory
from tests.helpers.database import run_migrations, to_asyncpg_url


@pytest.fixture(scope="session")
def postgres_database_url() -> Iterator[str]:
    with PostgresContainer("postgres:17-alpine") as postgres:
        yield to_asyncpg_url(postgres.get_connection_url())


@pytest.fixture(scope="session")
def migrated_database_url(postgres_database_url: str) -> str:
    run_migrations(postgres_database_url)
    return postgres_database_url


@pytest.fixture
async def db_engine(migrated_database_url: str) -> AsyncIterator[AsyncEngine]:
    from pydantic import SecretStr

    from core.config import Environment, LogLevel, Settings

    settings = Settings(
        app_env=Environment.TEST,
        log_level=LogLevel.INFO,
        debug=True,
        database_url=SecretStr(migrated_database_url),
        redis_url=SecretStr("redis://localhost:6379/0"),
        taskiq_broker_url=SecretStr("redis://localhost:6379/1"),
    )
    engine = create_engine(settings)
    yield engine
    await engine.dispose()


@pytest.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncIterator[AsyncSession]:
    session_factory = create_session_factory(db_engine)
    async with session_factory() as session:
        yield session
        await session.commit()
