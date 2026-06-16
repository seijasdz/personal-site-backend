from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.projects.application.dto.public_project_results import (
    PublicProjectListResult,
    PublicProjectResult,
)
from modules.projects.application.exceptions.project_application_errors import (
    ProjectNotFoundError,
)
from modules.projects.application.mappers.public_project_application_mapper import (
    PublicProjectApplicationMapper,
)
from modules.projects.application.queries.public_project_queries import (
    GetPublicProjectBySlugQuery,
    ListPublicProjectsQuery,
)
from modules.projects.domain.repositories.public_project_read_repository import (
    PublicProjectReadRepository,
)

RepositoryFactory = Callable[[object], PublicProjectReadRepository]


class ListPublicProjectsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: ListPublicProjectsQuery) -> PublicProjectListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        filters = PublicProjectApplicationMapper.to_list_filters(
            featured=query.featured,
            project_type=query.project_type,
        )
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_published(page_request, filters)
            return PublicProjectApplicationMapper.to_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )


class GetPublicProjectBySlugUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetPublicProjectBySlugQuery) -> PublicProjectResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            project = await repository.get_published_by_slug(query.slug)
            if project is None:
                raise ProjectNotFoundError(
                    f"Project not found: {query.slug!r}."
                )
            return PublicProjectApplicationMapper.to_detail_result(project)
