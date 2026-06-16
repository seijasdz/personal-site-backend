from infra.bootstrap.configuration import (
    build_get_home_config_use_case,
    build_get_site_settings_use_case,
    build_update_home_config_use_case,
    build_update_site_settings_use_case,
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


async def get_get_site_settings_use_case() -> GetSiteSettingsUseCase:
    return build_get_site_settings_use_case()


async def get_update_site_settings_use_case() -> UpdateSiteSettingsUseCase:
    return build_update_site_settings_use_case()


async def get_get_home_config_use_case() -> GetHomeConfigUseCase:
    return build_get_home_config_use_case()


async def get_update_home_config_use_case() -> UpdateHomeConfigUseCase:
    return build_update_home_config_use_case()
