from datetime import UTC, datetime

from modules.configuration.domain.constants import HOME_CONFIG_SINGLETON_ID
from modules.configuration.domain.entities.home_config import HomeConfig
from shared.value_objects.call_to_action import CallToAction


class HomeConfigFactory:
    @staticmethod
    def create(
        *,
        hero_title: str = "Build Better Systems",
        hero_subtitle: str = "Engineering portfolio and insights",
        hero_primary_cta: CallToAction | None = None,
        hero_secondary_cta: CallToAction | None = None,
        featured_projects_limit: int = 3,
        featured_posts_limit: int = 5,
        created_at: datetime | None = None,
    ) -> HomeConfig:
        timestamp = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return HomeConfig.create(
            hero_title=hero_title,
            hero_subtitle=hero_subtitle,
            hero_primary_cta=hero_primary_cta
            or CallToAction(label="View Projects", url="/projects", target="_self"),
            hero_secondary_cta=hero_secondary_cta
            or CallToAction(label="Contact Me", url="/contact", target="_self"),
            featured_projects_limit=featured_projects_limit,
            featured_posts_limit=featured_posts_limit,
            created_at=timestamp,
        )

    @staticmethod
    def existing(**kwargs) -> HomeConfig:
        home_config = HomeConfigFactory.create(**kwargs)
        assert home_config.id == HOME_CONFIG_SINGLETON_ID
        return home_config
