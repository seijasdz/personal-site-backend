from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.technologies.application.dto.public_technology_results import (
    PublicTechnologyListResult,
    PublicTechnologyResult,
)
from modules.technologies.application.exceptions.technology_application_errors import (
    TechnologyNotFoundError,
)
from modules.technologies.application.mappers.public_technology_application_mapper import (  # noqa: E501
    PublicTechnologyApplicationMapper,
)
from modules.technologies.application.queries.public_technology_queries import (
    GetPublicTechnologyBySlugQuery,
    ListPublicTechnologiesQuery,
)
from modules.technologies.domain.repositories.public_technology_read_repository import (
    PublicTechnologyReadRepository,
)

RepositoryFactory = Callable[[object], PublicTechnologyReadRepository]


class ListPublicTechnologiesUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(
        self,
        query: ListPublicTechnologiesQuery,
    ) -> PublicTechnologyListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_technologies(page_request)
            return PublicTechnologyApplicationMapper.to_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )


class GetPublicTechnologyBySlugUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(
        self,
        query: GetPublicTechnologyBySlugQuery,
    ) -> PublicTechnologyResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            technology = await repository.get_by_slug(query.slug)
            if technology is None:
                raise TechnologyNotFoundError(
                    f"Technology not found: {query.slug!r}."
                )
            return PublicTechnologyApplicationMapper.to_detail_result(technology)
