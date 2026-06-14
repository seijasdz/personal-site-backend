from pydantic import SecretStr
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from core.config import Environment, LogLevel, Settings
from infra.database import create_engine, create_session_factory

VALID_DATABASE_URL = (
    "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
)
VALID_REDIS_URL = "redis://localhost:6379/0"
VALID_TASKIQ_BROKER_URL = "redis://localhost:6379/1"


def _make_settings() -> Settings:
    return Settings(
        app_env=Environment.TEST,
        log_level=LogLevel.INFO,
        debug=True,
        database_url=SecretStr(VALID_DATABASE_URL),
        redis_url=SecretStr(VALID_REDIS_URL),
        taskiq_broker_url=SecretStr(VALID_TASKIQ_BROKER_URL),
    )


def test_create_session_factory_returns_async_sessionmaker() -> None:
    engine = create_engine(_make_settings())
    session_factory = create_session_factory(engine)

    assert isinstance(session_factory, async_sessionmaker)


def test_create_session_factory_configures_async_session() -> None:
    engine = create_engine(_make_settings())
    session_factory = create_session_factory(engine)

    assert session_factory.class_ is AsyncSession


def test_create_session_factory_integrates_with_engine() -> None:
    engine = create_engine(_make_settings())
    session_factory = create_session_factory(engine)

    assert session_factory.kw["bind"] is engine


def test_create_session_factory_uses_create_engine_by_default() -> None:
    session_factory = create_session_factory()

    assert isinstance(session_factory.kw["bind"], AsyncEngine)
