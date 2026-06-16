import pytest

from tests.unit.configuration.home_config_factory import HomeConfigFactory

from modules.configuration.domain.exceptions.configuration_errors import (
    InvalidCallToActionError,
    InvalidHomeConfigError,
)
from shared.value_objects.call_to_action import CallToAction


def test_home_config_create_requires_hero_title() -> None:
    with pytest.raises(InvalidHomeConfigError, match="hero_title"):
        HomeConfigFactory.create(hero_title="   ")


def test_home_config_create_requires_hero_subtitle() -> None:
    with pytest.raises(InvalidHomeConfigError, match="hero_subtitle"):
        HomeConfigFactory.create(hero_subtitle="   ")


def test_home_config_rejects_negative_featured_limits() -> None:
    with pytest.raises(InvalidHomeConfigError, match="featured_projects_limit"):
        HomeConfigFactory.create(featured_projects_limit=-1)

    with pytest.raises(InvalidHomeConfigError, match="featured_posts_limit"):
        HomeConfigFactory.create(featured_posts_limit=-1)


def test_home_config_rejects_empty_call_to_action_fields() -> None:
    with pytest.raises(InvalidCallToActionError, match="label"):
        HomeConfigFactory.create(
            hero_primary_cta=CallToAction(label=" ", url="/projects", target="_self")
        )

    with pytest.raises(InvalidCallToActionError, match="url"):
        HomeConfigFactory.create(
            hero_primary_cta=CallToAction(label="Projects", url=" ", target="_self")
        )

    with pytest.raises(InvalidCallToActionError, match="target"):
        HomeConfigFactory.create(
            hero_primary_cta=CallToAction(label="Projects", url="/projects", target=" ")
        )


def test_home_config_update_persists_changes() -> None:
    home_config = HomeConfigFactory.existing()
    updated_at = home_config.created_at
    primary_cta = CallToAction(label="Download Resume", url="/resume", target="_blank")

    home_config.update(
        hero_title="Updated Hero",
        hero_subtitle="Updated subtitle",
        hero_primary_cta=primary_cta,
        hero_secondary_cta=home_config.hero_secondary_cta,
        featured_projects_limit=4,
        featured_posts_limit=6,
        updated_at=updated_at,
    )

    assert home_config.hero_title == "Updated Hero"
    assert home_config.hero_primary_cta.label == "Download Resume"
    assert home_config.featured_projects_limit == 4
