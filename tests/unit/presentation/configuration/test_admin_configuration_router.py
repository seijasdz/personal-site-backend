from datetime import UTC, datetime

from tests.unit.presentation.configuration.conftest import (
    FakeGetHomeConfigUseCase,
    FakeGetSiteSettingsUseCase,
    FakeUpdateHomeConfigUseCase,
    FakeUpdateSiteSettingsUseCase,
)

from core.uuid7 import uuid7
from modules.configuration.application.commands.configuration_commands import (
    UpdateHomeConfigCommand,
    UpdateSiteSettingsCommand,
)
from modules.configuration.application.dto.configuration_results import (
    HomeConfigResult,
    SiteSettingsResult,
)
from modules.configuration.application.exceptions.configuration_application_errors import (
    HomeConfigNotFoundError,
    SiteSettingsNotFoundError,
)
from modules.configuration.application.queries.configuration_queries import (
    GetHomeConfigQuery,
    GetSiteSettingsQuery,
)
from modules.configuration.presentation.dependencies.authorization import (
    require_configuration_access,
)
from modules.configuration.presentation.dependencies.configuration_dependencies import (
    get_get_home_config_use_case,
    get_get_site_settings_use_case,
    get_update_home_config_use_case,
    get_update_site_settings_use_case,
)
from shared.value_objects.call_to_action import CallToAction
from shared.value_objects.seo_meta import SeoMeta


def test_admin_configuration_routes_are_registered(
    authenticated_configuration_client,
) -> None:
    paths = authenticated_configuration_client.app.openapi()["paths"]

    assert "/api/v1/admin/configuration/site-settings" in paths
    assert "/api/v1/admin/configuration/home" in paths


def test_get_site_settings_returns_not_found(
    authenticated_configuration_app,
    authenticated_configuration_client,
) -> None:
    fake_use_case = FakeGetSiteSettingsUseCase()

    async def execute(query: GetSiteSettingsQuery) -> SiteSettingsResult:
        _ = query
        raise SiteSettingsNotFoundError("Site settings have not been initialized.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_configuration_app.dependency_overrides[
        get_get_site_settings_use_case
    ] = lambda: fake_use_case

    response = authenticated_configuration_client.get(
        "/api/v1/admin/configuration/site-settings",
    )

    assert response.status_code == 404


def test_update_site_settings_returns_ok(
    authenticated_configuration_app,
    authenticated_configuration_client,
) -> None:
    site_settings_id = uuid7()
    updated_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeUpdateSiteSettingsUseCase()

    async def execute(command: UpdateSiteSettingsCommand) -> SiteSettingsResult:
        assert command.site_name == "CMD Portfolio"
        return SiteSettingsResult(
            site_settings_id=site_settings_id,
            site_name=command.site_name,
            site_description=command.site_description,
            site_url=command.site_url,
            logo_media_id=command.logo_media_id,
            site_owner_media_id=command.site_owner_media_id,
            owner_links=command.owner_links,
            default_seo=command.default_seo,
            created_at=updated_at,
            updated_at=updated_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_configuration_app.dependency_overrides[
        get_update_site_settings_use_case
    ] = lambda: fake_use_case

    response = authenticated_configuration_client.put(
        "/api/v1/admin/configuration/site-settings",
        json={
            "site_name": "CMD Portfolio",
            "site_description": "Description",
            "site_url": "https://example.com",
            "logo_media_id": None,
            "site_owner_media_id": None,
            "owner_links": {
                "facebook": None,
                "instagram": None,
                "x": None,
                "github": "https://github.com/example",
                "linkedin": None,
                "upwork": None,
            },
            "default_seo": {
                "title": "SEO",
                "description": "",
                "keywords": "",
                "og_image": "",
            },
        },
    )

    assert response.status_code == 200
    assert response.json()["site_settings_id"] == str(site_settings_id)


def test_get_home_config_returns_not_found(
    authenticated_configuration_app,
    authenticated_configuration_client,
) -> None:
    fake_use_case = FakeGetHomeConfigUseCase()

    async def execute(query: GetHomeConfigQuery) -> HomeConfigResult:
        _ = query
        raise HomeConfigNotFoundError("Home configuration has not been initialized.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_configuration_app.dependency_overrides[
        get_get_home_config_use_case
    ] = lambda: fake_use_case

    response = authenticated_configuration_client.get(
        "/api/v1/admin/configuration/home",
    )

    assert response.status_code == 404


def test_update_home_config_returns_ok(
    authenticated_configuration_app,
    authenticated_configuration_client,
) -> None:
    home_config_id = uuid7()
    updated_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeUpdateHomeConfigUseCase()

    async def execute(command: UpdateHomeConfigCommand) -> HomeConfigResult:
        assert command.hero_title == "Hero"
        return HomeConfigResult(
            home_config_id=home_config_id,
            hero_title=command.hero_title,
            hero_subtitle=command.hero_subtitle,
            hero_primary_cta=command.hero_primary_cta,
            hero_secondary_cta=command.hero_secondary_cta,
            featured_projects_limit=command.featured_projects_limit,
            featured_posts_limit=command.featured_posts_limit,
            created_at=updated_at,
            updated_at=updated_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_configuration_app.dependency_overrides[
        get_update_home_config_use_case
    ] = lambda: fake_use_case

    response = authenticated_configuration_client.put(
        "/api/v1/admin/configuration/home",
        json={
            "hero_title": "Hero",
            "hero_subtitle": "Subtitle",
            "hero_primary_cta": {
                "label": "View Projects",
                "url": "/projects",
                "target": "_self",
            },
            "hero_secondary_cta": {
                "label": "Contact Me",
                "url": "/contact",
                "target": "_self",
            },
            "featured_projects_limit": 3,
            "featured_posts_limit": 5,
        },
    )

    assert response.status_code == 200
    assert response.json()["home_config_id"] == str(home_config_id)


def test_configuration_routes_require_authentication(configuration_client) -> None:
    response = configuration_client.get("/api/v1/admin/configuration/site-settings")
    assert response.status_code == 401


def test_configuration_routes_reject_unauthorized_role(
    authenticated_configuration_app,
    authenticated_configuration_client,
) -> None:
    from modules.auth.application.exceptions.authorization_errors import (
        InsufficientRoleError,
    )

    async def deny_access() -> None:
        raise InsufficientRoleError("Role 'viewer' is not authorized.")

    authenticated_configuration_app.dependency_overrides[require_configuration_access] = (
        deny_access
    )

    response = authenticated_configuration_client.get(
        "/api/v1/admin/configuration/site-settings",
    )

    assert response.status_code == 403


def test_update_site_settings_returns_422_for_missing_required_fields(
    authenticated_configuration_client,
) -> None:
    response = authenticated_configuration_client.put(
        "/api/v1/admin/configuration/site-settings",
        json={
            "site_name": "",
            "site_description": "Description",
            "site_url": "https://example.com",
            "default_seo": {
                "title": "SEO",
                "description": "",
                "keywords": "",
                "og_image": "",
            },
        },
    )

    assert response.status_code == 422


def test_update_home_config_returns_422_for_negative_limit(
    authenticated_configuration_client,
) -> None:
    response = authenticated_configuration_client.put(
        "/api/v1/admin/configuration/home",
        json={
            "hero_title": "Hero",
            "hero_subtitle": "Subtitle",
            "hero_primary_cta": {
                "label": "View Projects",
                "url": "/projects",
                "target": "_self",
            },
            "hero_secondary_cta": {
                "label": "Contact Me",
                "url": "/contact",
                "target": "_self",
            },
            "featured_projects_limit": -1,
            "featured_posts_limit": 5,
        },
    )

    assert response.status_code == 422
