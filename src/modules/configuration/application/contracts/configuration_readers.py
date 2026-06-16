from abc import ABC, abstractmethod

from modules.configuration.application.dto.configuration_results import (
    HomeConfigResult,
    SiteSettingsResult,
)


class SiteSettingsReader(ABC):
    @abstractmethod
    async def get_site_settings(self) -> SiteSettingsResult: ...


class HomeConfigReader(ABC):
    @abstractmethod
    async def get_home_config(self) -> HomeConfigResult: ...
