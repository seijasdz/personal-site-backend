from sqlalchemy.ext.asyncio import AsyncEngine

from core.config import Settings
from infra.database import create_engine
from tests.helpers.settings import VALID_DATABASE_URL, make_test_settings


def _make_settings(**overrides: object) -> Settings:
    return make_test_settings(**overrides)


def test_create_engine_returns_async_engine() -> None:
    engine = create_engine(_make_settings())

    assert isinstance(engine, AsyncEngine)


def test_create_engine_uses_database_url_from_settings() -> None:
    engine = create_engine(_make_settings())

    assert engine.url.render_as_string(hide_password=False) == VALID_DATABASE_URL


def test_create_engine_does_not_require_connectivity() -> None:
    engine = create_engine(_make_settings())

    assert "Connections in pool: 0" in engine.pool.status()
