from abc import ABC, abstractmethod

from modules.configuration.domain.entities.home_config import HomeConfig
from modules.configuration.domain.entities.site_settings import SiteSettings


class SiteSettingsRepository(ABC):
    @abstractmethod
    async def get(self) -> SiteSettings | None: ...

    @abstractmethod
    async def save(self, site_settings: SiteSettings) -> None: ...


class HomeConfigRepository(ABC):
    @abstractmethod
    async def get(self) -> HomeConfig | None: ...

    @abstractmethod
    async def save(self, home_config: HomeConfig) -> None: ...
