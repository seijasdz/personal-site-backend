from modules.configuration.application.dto.configuration_results import (
    HomeConfigResult,
    SiteSettingsResult,
)
from modules.configuration.domain.entities.home_config import HomeConfig
from modules.configuration.domain.entities.site_settings import SiteSettings


class ConfigurationApplicationMapper:
    @staticmethod
    def to_site_settings_result(site_settings: SiteSettings) -> SiteSettingsResult:
        return SiteSettingsResult(
            site_settings_id=site_settings.id,
            site_name=site_settings.site_name,
            site_description=site_settings.site_description,
            site_url=site_settings.site_url,
            logo_media_id=site_settings.logo_media_id,
            site_owner_media_id=site_settings.site_owner_media_id,
            owner_links=site_settings.owner_links,
            default_seo=site_settings.default_seo,
            created_at=site_settings.created_at,
            updated_at=site_settings.updated_at,
        )

    @staticmethod
    def to_home_config_result(home_config: HomeConfig) -> HomeConfigResult:
        return HomeConfigResult(
            home_config_id=home_config.id,
            hero_title=home_config.hero_title,
            hero_subtitle=home_config.hero_subtitle,
            hero_primary_cta=home_config.hero_primary_cta,
            hero_secondary_cta=home_config.hero_secondary_cta,
            featured_projects_limit=home_config.featured_projects_limit,
            featured_posts_limit=home_config.featured_posts_limit,
            created_at=home_config.created_at,
            updated_at=home_config.updated_at,
        )
