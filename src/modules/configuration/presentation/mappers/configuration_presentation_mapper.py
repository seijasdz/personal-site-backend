from modules.configuration.application.commands.configuration_commands import (
    UpdateHomeConfigCommand,
    UpdateSiteSettingsCommand,
)
from modules.configuration.application.dto.configuration_results import (
    HomeConfigResult,
    SiteSettingsResult,
)
from modules.configuration.presentation.requests.configuration_requests import (
    UpdateHomeConfigRequest,
    UpdateSiteSettingsRequest,
)
from modules.configuration.presentation.responses.configuration_responses import (
    CallToActionResponse,
    HomeConfigResponse,
    SeoMetaResponse,
    SiteSettingsResponse,
)
from shared.value_objects.call_to_action import CallToAction
from shared.value_objects.seo_meta import SeoMeta


class ConfigurationPresentationMapper:
    @staticmethod
    def to_update_site_settings_command(
        request: UpdateSiteSettingsRequest,
    ) -> UpdateSiteSettingsCommand:
        seo_meta = request.default_seo
        return UpdateSiteSettingsCommand(
            site_name=request.site_name,
            site_description=request.site_description,
            site_url=request.site_url,
            logo_media_id=request.logo_media_id,
            site_owner_media_id=request.site_owner_media_id,
            default_seo=SeoMeta(
                title=seo_meta.title,
                description=seo_meta.description,
                keywords=seo_meta.keywords,
                og_image=seo_meta.og_image,
            ),
        )

    @staticmethod
    def to_update_home_config_command(
        request: UpdateHomeConfigRequest,
    ) -> UpdateHomeConfigCommand:
        return UpdateHomeConfigCommand(
            hero_title=request.hero_title,
            hero_subtitle=request.hero_subtitle,
            hero_primary_cta=_to_call_to_action(request.hero_primary_cta),
            hero_secondary_cta=_to_call_to_action(request.hero_secondary_cta),
            featured_projects_limit=request.featured_projects_limit,
            featured_posts_limit=request.featured_posts_limit,
        )

    @staticmethod
    def to_site_settings_response(
        result: SiteSettingsResult,
    ) -> SiteSettingsResponse:
        return SiteSettingsResponse(
            site_settings_id=result.site_settings_id,
            site_name=result.site_name,
            site_description=result.site_description,
            site_url=result.site_url,
            logo_media_id=result.logo_media_id,
            site_owner_media_id=result.site_owner_media_id,
            default_seo=SeoMetaResponse(
                title=result.default_seo.title,
                description=result.default_seo.description,
                keywords=result.default_seo.keywords,
                og_image=result.default_seo.og_image,
            ),
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    @staticmethod
    def to_home_config_response(result: HomeConfigResult) -> HomeConfigResponse:
        return HomeConfigResponse(
            home_config_id=result.home_config_id,
            hero_title=result.hero_title,
            hero_subtitle=result.hero_subtitle,
            hero_primary_cta=_to_call_to_action_response(result.hero_primary_cta),
            hero_secondary_cta=_to_call_to_action_response(result.hero_secondary_cta),
            featured_projects_limit=result.featured_projects_limit,
            featured_posts_limit=result.featured_posts_limit,
            created_at=result.created_at,
            updated_at=result.updated_at,
        )


def _to_call_to_action(request) -> CallToAction:
    return CallToAction(
        label=request.label,
        url=request.url,
        target=request.target,
    )


def _to_call_to_action_response(call_to_action: CallToAction) -> CallToActionResponse:
    return CallToActionResponse(
        label=call_to_action.label,
        url=call_to_action.url,
        target=call_to_action.target,
    )
