from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from core.config import Settings
from infra.database import create_engine, create_session_factory
from tests.helpers.settings import make_test_settings


def _make_settings(**overrides: object) -> Settings:
    return make_test_settings(**overrides)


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
