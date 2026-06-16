from sqlalchemy.ext.asyncio import AsyncSession

from modules.configuration.domain.constants import SITE_SETTINGS_SINGLETON_ID
from modules.configuration.domain.entities.site_settings import SiteSettings
from modules.configuration.domain.repositories.configuration_repositories import (
    SiteSettingsRepository,
)
from modules.configuration.infrastructure.database.configuration_models import (
    SiteSettingsModel,
)
from modules.configuration.infrastructure.mappers.configuration_mappers import (
    SiteSettingsMapper,
)


class SqlAlchemySiteSettingsRepository(SiteSettingsRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self) -> SiteSettings | None:
        model = await self._session.get(SiteSettingsModel, SITE_SETTINGS_SINGLETON_ID)
        if model is None:
            return None
        return SiteSettingsMapper.to_domain(model)

    async def save(self, site_settings: SiteSettings) -> None:
        model = await self._session.get(SiteSettingsModel, site_settings.id)
        if model is None:
            self._session.add(SiteSettingsMapper.to_model(site_settings))
        else:
            SiteSettingsMapper.update_model(model, site_settings)
        await self._session.flush()
