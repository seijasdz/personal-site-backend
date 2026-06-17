from datetime import UTC, datetime

from tests.unit.configuration.conftest import SiteSettingsFactory
from tests.unit.configuration.home_config_factory import HomeConfigFactory

from modules.configuration.infrastructure.mappers.configuration_mappers import (
    HomeConfigMapper,
    SiteSettingsMapper,
)


def test_site_settings_mapper_round_trip() -> None:
    settings = SiteSettingsFactory.existing(
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    model = SiteSettingsMapper.to_model(settings)
    loaded = SiteSettingsMapper.to_domain(model)

    assert loaded.site_name == settings.site_name
    assert loaded.default_seo.title == settings.default_seo.title
    assert loaded.owner_links.github == settings.owner_links.github


def test_home_config_mapper_round_trip() -> None:
    home_config = HomeConfigFactory.existing(
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    model = HomeConfigMapper.to_model(home_config)
    loaded = HomeConfigMapper.to_domain(model)

    assert loaded.hero_title == home_config.hero_title
    assert loaded.hero_primary_cta.label == home_config.hero_primary_cta.label
