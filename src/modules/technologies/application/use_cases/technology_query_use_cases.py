from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.technologies.application.dto.technology_results import (
    TechnologyListResult,
    TechnologyResult,
)
from modules.technologies.application.exceptions.technology_application_errors import (
    TechnologyNotFoundError,
)
from modules.technologies.application.mappers.technology_application_mapper import (
    TechnologyApplicationMapper,
)
from modules.technologies.application.queries.technology_queries import (
    GetTechnologyBySlugQuery,
    GetTechnologyQuery,
    ListTechnologiesQuery,
)
from modules.technologies.domain.repositories.technology_repository import (
    TechnologyRepository,
)

RepositoryFactory = Callable[[object], TechnologyRepository]


class GetTechnologyUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetTechnologyQuery) -> TechnologyResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            technology = await repository.get_by_id(query.technology_id)

        if technology is None:
            raise TechnologyNotFoundError(
                f"Technology not found: {query.technology_id!r}."
            )

        return TechnologyApplicationMapper.to_technology_result(technology)


class GetTechnologyBySlugUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetTechnologyBySlugQuery) -> TechnologyResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            technology = await repository.get_by_slug(query.slug)

        if technology is None:
            raise TechnologyNotFoundError(f"Technology not found: {query.slug!r}.")

        return TechnologyApplicationMapper.to_technology_result(technology)


class ListTechnologiesUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: ListTechnologiesQuery) -> TechnologyListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            paginated = await repository.list_active(page_request)

        return TechnologyApplicationMapper.to_list_result(
            items=paginated.items,
            page=paginated.page,
            page_size=paginated.page_size,
            total=paginated.total,
            pages=paginated.pages,
        )
