from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from modules.configuration.application.dto.configuration_results import (
    HomeConfigResult,
)
from modules.configuration.application.exceptions.configuration_application_errors import (  # noqa: E501
    HomeConfigNotFoundError,
)
from modules.configuration.application.mappers.configuration_application_mapper import (
    ConfigurationApplicationMapper,
)
from modules.configuration.application.queries.configuration_queries import (
    GetHomeConfigQuery,
)
from modules.configuration.domain.repositories.configuration_repositories import (
    HomeConfigRepository,
)

RepositoryFactory = Callable[[object], HomeConfigRepository]


class GetHomeConfigUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetHomeConfigQuery) -> HomeConfigResult:
        _ = query
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            home_config = await repository.get()
            if home_config is None:
                raise HomeConfigNotFoundError(
                    "Home configuration has not been initialized."
                )
            return ConfigurationApplicationMapper.to_home_config_result(home_config)

    async def get_home_config(self) -> HomeConfigResult:
        return await self.execute(GetHomeConfigQuery())
