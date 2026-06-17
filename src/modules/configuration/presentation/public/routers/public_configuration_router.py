from typing import Annotated

from fastapi import APIRouter, Depends

from modules.configuration.application.queries.configuration_queries import (
    GetSiteSettingsQuery,
)
from modules.configuration.application.use_cases.get_site_settings_use_case import (
    GetSiteSettingsUseCase,
)
from modules.configuration.presentation.public.dependencies.public_configuration_dependencies import (  # noqa: E501
    get_get_public_site_settings_use_case,
)
from modules.configuration.presentation.public.mappers.public_configuration_presentation_mapper import (  # noqa: E501
    PublicConfigurationPresentationMapper,
)
from modules.configuration.presentation.public.responses.public_configuration_responses import (  # noqa: E501
    PublicSiteSettingsResponse,
)

router = APIRouter(
    prefix="/public/configuration",
    tags=["public-configuration"],
)


@router.get("/site-settings", response_model=PublicSiteSettingsResponse)
async def get_public_site_settings(
    use_case: Annotated[
        GetSiteSettingsUseCase,
        Depends(get_get_public_site_settings_use_case),
    ],
) -> PublicSiteSettingsResponse:
    result = await use_case.execute(GetSiteSettingsQuery())
    return PublicConfigurationPresentationMapper.to_public_site_settings_response(
        result
    )
