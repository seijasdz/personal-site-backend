from modules.configuration.application.dto.configuration_results import (
    SiteSettingsResult,
)
from modules.configuration.presentation.public.responses.public_configuration_responses import (  # noqa: E501
    PublicSiteSettingsResponse,
)
from modules.configuration.presentation.responses.configuration_responses import (
    SeoMetaResponse,
)


class PublicConfigurationPresentationMapper:
    @staticmethod
    def to_public_site_settings_response(
        result: SiteSettingsResult,
    ) -> PublicSiteSettingsResponse:
        return PublicSiteSettingsResponse(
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
        )
