from sqlalchemy.ext.asyncio import AsyncSession

from modules.configuration.domain.constants import HOME_CONFIG_SINGLETON_ID
from modules.configuration.domain.entities.home_config import HomeConfig
from modules.configuration.domain.repositories.configuration_repositories import (
    HomeConfigRepository,
)
from modules.configuration.infrastructure.database.configuration_models import (
    HomeConfigModel,
)
from modules.configuration.infrastructure.mappers.configuration_mappers import (
    HomeConfigMapper,
)


class SqlAlchemyHomeConfigRepository(HomeConfigRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self) -> HomeConfig | None:
        model = await self._session.get(HomeConfigModel, HOME_CONFIG_SINGLETON_ID)
        if model is None:
            return None
        return HomeConfigMapper.to_domain(model)

    async def save(self, home_config: HomeConfig) -> None:
        model = await self._session.get(HomeConfigModel, home_config.id)
        if model is None:
            self._session.add(HomeConfigMapper.to_model(home_config))
        else:
            HomeConfigMapper.update_model(model, home_config)
        await self._session.flush()
