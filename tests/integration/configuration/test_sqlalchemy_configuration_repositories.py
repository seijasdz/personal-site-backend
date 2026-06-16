from datetime import UTC, datetime

import pytest

from tests.unit.configuration.conftest import SiteSettingsFactory
from tests.unit.configuration.home_config_factory import HomeConfigFactory

from infra.database.session import create_session_factory
from modules.configuration.infrastructure.repositories.sqlalchemy_home_config_repository import (  # noqa: E501
    SqlAlchemyHomeConfigRepository,
)
from modules.configuration.infrastructure.repositories.sqlalchemy_site_settings_repository import (  # noqa: E501
    SqlAlchemySiteSettingsRepository,
)


@pytest.mark.asyncio
async def test_site_settings_repository_save_and_get(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    settings = SiteSettingsFactory.existing(
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemySiteSettingsRepository(session)
        await repository.save(settings)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemySiteSettingsRepository(session)
        loaded = await repository.get()

    assert loaded is not None
    assert loaded.site_name == "CMD Portfolio"


@pytest.mark.asyncio
async def test_home_config_repository_save_and_get(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    home_config = HomeConfigFactory.existing(
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyHomeConfigRepository(session)
        await repository.save(home_config)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyHomeConfigRepository(session)
        loaded = await repository.get()

    assert loaded is not None
    assert loaded.hero_title == "Build Better Systems"
    assert loaded.hero_primary_cta.url == "/projects"
