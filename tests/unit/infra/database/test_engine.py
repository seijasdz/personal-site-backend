from pydantic import SecretStr
from sqlalchemy.ext.asyncio import AsyncEngine

from core.config import Environment, LogLevel, Settings
from infra.database import create_engine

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


def test_create_engine_returns_async_engine() -> None:
    engine = create_engine(_make_settings())

    assert isinstance(engine, AsyncEngine)


def test_create_engine_uses_database_url_from_settings() -> None:
    engine = create_engine(_make_settings())

    assert (
        engine.url.render_as_string(hide_password=False) == VALID_DATABASE_URL
    )


def test_create_engine_does_not_require_connectivity() -> None:
    engine = create_engine(_make_settings())

    assert "Connections in pool: 0" in engine.pool.status()
