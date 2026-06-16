from typing import Annotated

from fastapi import APIRouter, Depends

from modules.auth.presentation.models.current_user import CurrentUser
from modules.configuration.application.queries.configuration_queries import (
    GetHomeConfigQuery,
    GetSiteSettingsQuery,
)
from modules.configuration.application.use_cases.get_home_config_use_case import (
    GetHomeConfigUseCase,
)
from modules.configuration.application.use_cases.get_site_settings_use_case import (
    GetSiteSettingsUseCase,
)
from modules.configuration.application.use_cases.update_home_config_use_case import (
    UpdateHomeConfigUseCase,
)
from modules.configuration.application.use_cases.update_site_settings_use_case import (
    UpdateSiteSettingsUseCase,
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
from modules.configuration.presentation.mappers.configuration_presentation_mapper import (  # noqa: E501
    ConfigurationPresentationMapper,
)
from modules.configuration.presentation.requests.configuration_requests import (
    UpdateHomeConfigRequest,
    UpdateSiteSettingsRequest,
)
from modules.configuration.presentation.responses.configuration_responses import (
    HomeConfigResponse,
    SiteSettingsResponse,
)

router = APIRouter(prefix="/admin/configuration", tags=["admin-configuration"])


@router.get("/site-settings", response_model=SiteSettingsResponse)
async def get_site_settings(
    current_user: Annotated[CurrentUser, Depends(require_configuration_access)],
    use_case: Annotated[
        GetSiteSettingsUseCase,
        Depends(get_get_site_settings_use_case),
    ],
) -> SiteSettingsResponse:
    _ = current_user
    result = await use_case.execute(GetSiteSettingsQuery())
    return ConfigurationPresentationMapper.to_site_settings_response(result)


@router.put("/site-settings", response_model=SiteSettingsResponse)
async def update_site_settings(
    request: UpdateSiteSettingsRequest,
    current_user: Annotated[CurrentUser, Depends(require_configuration_access)],
    use_case: Annotated[
        UpdateSiteSettingsUseCase,
        Depends(get_update_site_settings_use_case),
    ],
) -> SiteSettingsResponse:
    _ = current_user
    result = await use_case.execute(
        ConfigurationPresentationMapper.to_update_site_settings_command(request)
    )
    return ConfigurationPresentationMapper.to_site_settings_response(result)


@router.get("/home", response_model=HomeConfigResponse)
async def get_home_config(
    current_user: Annotated[CurrentUser, Depends(require_configuration_access)],
    use_case: Annotated[
        GetHomeConfigUseCase,
        Depends(get_get_home_config_use_case),
    ],
) -> HomeConfigResponse:
    _ = current_user
    result = await use_case.execute(GetHomeConfigQuery())
    return ConfigurationPresentationMapper.to_home_config_response(result)


@router.put("/home", response_model=HomeConfigResponse)
async def update_home_config(
    request: UpdateHomeConfigRequest,
    current_user: Annotated[CurrentUser, Depends(require_configuration_access)],
    use_case: Annotated[
        UpdateHomeConfigUseCase,
        Depends(get_update_home_config_use_case),
    ],
) -> HomeConfigResponse:
    _ = current_user
    result = await use_case.execute(
        ConfigurationPresentationMapper.to_update_home_config_command(request)
    )
    return ConfigurationPresentationMapper.to_home_config_response(result)
