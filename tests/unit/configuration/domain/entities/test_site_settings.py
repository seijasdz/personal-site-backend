import pytest

from tests.unit.configuration.conftest import SiteSettingsFactory

from modules.configuration.domain.exceptions.configuration_errors import (
    InvalidSiteSettingsError,
)
from shared.value_objects.owner_links import OwnerLinks
from shared.value_objects.seo_meta import SeoMeta


def test_site_settings_create_requires_site_name() -> None:
    with pytest.raises(InvalidSiteSettingsError, match="site_name"):
        SiteSettingsFactory.create(site_name="   ")


def test_site_settings_create_requires_site_description() -> None:
    with pytest.raises(InvalidSiteSettingsError, match="site_description"):
        SiteSettingsFactory.create(site_description="   ")


def test_site_settings_create_requires_site_url() -> None:
    with pytest.raises(InvalidSiteSettingsError, match="site_url"):
        SiteSettingsFactory.create(site_url="   ")


def test_site_settings_update_persists_changes() -> None:
    settings = SiteSettingsFactory.existing()
    updated_at = settings.created_at

    settings.update(
        site_name="Updated Portfolio",
        site_description="Updated description",
        site_url="https://updated.example.com",
        logo_media_id=None,
        site_owner_media_id=None,
        owner_links=OwnerLinks(github="https://github.com/example"),
        default_seo=SeoMeta(title="Updated SEO"),
        updated_at=updated_at,
    )

    assert settings.site_name == "Updated Portfolio"
    assert settings.default_seo.title == "Updated SEO"
    assert settings.owner_links.github == "https://github.com/example"


def test_site_settings_rejects_invalid_owner_link_url() -> None:
    settings = SiteSettingsFactory.existing()

    with pytest.raises(InvalidSiteSettingsError, match="owner_links.github"):
        settings.update(
            site_name=settings.site_name,
            site_description=settings.site_description,
            site_url=settings.site_url,
            logo_media_id=None,
            site_owner_media_id=None,
            owner_links=OwnerLinks(github="not-a-url"),
            default_seo=settings.default_seo,
            updated_at=settings.updated_at,
        )
