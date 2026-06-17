from datetime import UTC, datetime

from tests.unit.presentation.configuration.conftest import FakeGetSiteSettingsUseCase

from core.uuid7 import uuid7
from modules.configuration.application.dto.configuration_results import (
    SiteSettingsResult,
)
from modules.configuration.application.exceptions.configuration_application_errors import (  # noqa: E501
    SiteSettingsNotFoundError,
)
from modules.configuration.application.queries.configuration_queries import (
    GetSiteSettingsQuery,
)
from modules.configuration.presentation.public.dependencies.public_configuration_dependencies import (  # noqa: E501
    get_get_public_site_settings_use_case,
)
from shared.value_objects.owner_links import OwnerLinks
from shared.value_objects.seo_meta import SeoMeta


def test_public_site_settings_route_is_registered(
    configuration_client,
) -> None:
    paths = configuration_client.app.openapi()["paths"]

    assert "/api/v1/public/configuration/site-settings" in paths
    assert "get" in paths["/api/v1/public/configuration/site-settings"]


def test_get_public_site_settings_returns_public_response(
    configuration_app,
    configuration_client,
) -> None:
    site_settings_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    updated_at = datetime(2026, 1, 2, tzinfo=UTC)
    logo_media_id = uuid7()
    owner_media_id = uuid7()
    fake_use_case = FakeGetSiteSettingsUseCase()

    async def execute(query: GetSiteSettingsQuery) -> SiteSettingsResult:
        assert query == GetSiteSettingsQuery()
        return SiteSettingsResult(
            site_settings_id=site_settings_id,
            site_name="CMD Portfolio",
            site_description="Engineering portfolio platform",
            site_url="https://example.com",
            logo_media_id=logo_media_id,
            site_owner_media_id=owner_media_id,
            owner_links=OwnerLinks(
                github="https://github.com/example",
                linkedin="https://linkedin.com/in/example",
            ),
            default_seo=SeoMeta(
                title="CMD Portfolio",
                description="Engineering portfolio",
                keywords="engineering,portfolio",
                og_image="https://example.com/og.png",
            ),
            created_at=created_at,
            updated_at=updated_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    configuration_app.dependency_overrides[get_get_public_site_settings_use_case] = (
        lambda: fake_use_case
    )

    response = configuration_client.get("/api/v1/public/configuration/site-settings")

    assert response.status_code == 200
    assert response.json() == {
        "site_name": "CMD Portfolio",
        "site_description": "Engineering portfolio platform",
        "site_url": "https://example.com",
        "logo_media_id": response.json()["logo_media_id"],
        "site_owner_media_id": response.json()["site_owner_media_id"],
        "owner_links": {
            "facebook": None,
            "instagram": None,
            "x": None,
            "github": "https://github.com/example",
            "linkedin": "https://linkedin.com/in/example",
            "upwork": None,
        },
        "default_seo": {
            "title": "CMD Portfolio",
            "description": "Engineering portfolio",
            "keywords": "engineering,portfolio",
            "og_image": "https://example.com/og.png",
        },
    }
    assert "site_settings_id" not in response.json()
    assert "created_at" not in response.json()
    assert "updated_at" not in response.json()


def test_get_public_site_settings_returns_404_when_not_found(
    configuration_app,
    configuration_client,
) -> None:
    fake_use_case = FakeGetSiteSettingsUseCase()

    async def execute(_query: GetSiteSettingsQuery) -> SiteSettingsResult:
        raise SiteSettingsNotFoundError("Site settings have not been initialized.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    configuration_app.dependency_overrides[get_get_public_site_settings_use_case] = (
        lambda: fake_use_case
    )

    response = configuration_client.get("/api/v1/public/configuration/site-settings")

    assert response.status_code == 404


def test_get_public_site_settings_does_not_require_authentication(
    configuration_app,
    configuration_client,
) -> None:
    fake_use_case = FakeGetSiteSettingsUseCase()

    async def execute(_query: GetSiteSettingsQuery) -> SiteSettingsResult:
        raise SiteSettingsNotFoundError("Site settings have not been initialized.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    configuration_app.dependency_overrides[get_get_public_site_settings_use_case] = (
        lambda: fake_use_case
    )

    response = configuration_client.get("/api/v1/public/configuration/site-settings")

    assert response.status_code != 401
