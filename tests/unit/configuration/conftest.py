from datetime import UTC, datetime

from modules.configuration.domain.constants import SITE_SETTINGS_SINGLETON_ID
from modules.configuration.domain.entities.site_settings import SiteSettings
from shared.value_objects.owner_links import OwnerLinks
from shared.value_objects.seo_meta import SeoMeta


class SiteSettingsFactory:
    @staticmethod
    def create(
        *,
        site_name: str = "CMD Portfolio",
        site_description: str = "Personal portfolio platform",
        site_url: str = "https://example.com",
        logo_media_id=None,
        site_owner_media_id=None,
        owner_links: OwnerLinks | None = None,
        default_seo: SeoMeta | None = None,
        created_at: datetime | None = None,
    ) -> SiteSettings:
        timestamp = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return SiteSettings.create(
            site_name=site_name,
            site_description=site_description,
            site_url=site_url,
            logo_media_id=logo_media_id,
            site_owner_media_id=site_owner_media_id,
            owner_links=owner_links or OwnerLinks(),
            default_seo=default_seo or SeoMeta(title="Default SEO"),
            created_at=timestamp,
        )

    @staticmethod
    def existing(**kwargs) -> SiteSettings:
        settings = SiteSettingsFactory.create(**kwargs)
        assert settings.id == SITE_SETTINGS_SINGLETON_ID
        return settings
