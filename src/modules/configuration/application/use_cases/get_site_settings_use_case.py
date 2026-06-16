from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from modules.configuration.application.dto.configuration_results import (
    SiteSettingsResult,
)
from modules.configuration.application.exceptions.configuration_application_errors import (  # noqa: E501
    SiteSettingsNotFoundError,
)
from modules.configuration.application.mappers.configuration_application_mapper import (
    ConfigurationApplicationMapper,
)
from modules.configuration.application.queries.configuration_queries import (
    GetSiteSettingsQuery,
)
from modules.configuration.domain.repositories.configuration_repositories import (
    SiteSettingsRepository,
)

RepositoryFactory = Callable[[object], SiteSettingsRepository]


class GetSiteSettingsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetSiteSettingsQuery) -> SiteSettingsResult:
        _ = query
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            site_settings = await repository.get()
            if site_settings is None:
                raise SiteSettingsNotFoundError(
                    "Site settings have not been initialized."
                )
            return ConfigurationApplicationMapper.to_site_settings_result(site_settings)

    async def get_site_settings(self) -> SiteSettingsResult:
        return await self.execute(GetSiteSettingsQuery())
