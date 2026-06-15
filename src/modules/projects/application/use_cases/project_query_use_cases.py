from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.projects.application.dto.project_results import (
    ProjectListResult,
    ProjectResult,
)
from modules.projects.application.exceptions.project_application_errors import (  # noqa: E501
    ProjectNotFoundError,
)
from modules.projects.application.mappers.project_application_mapper import (
    ProjectApplicationMapper,
)
from modules.projects.application.queries.project_queries import (
    GetProjectBySlugQuery,
    GetProjectQuery,
    ListProjectsQuery,
)
from modules.projects.domain.repositories.project_repository import ProjectRepository

RepositoryFactory = Callable[[object], ProjectRepository]


class GetProjectUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetProjectQuery) -> ProjectResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            project = await repository.get_by_id(query.project_id)
            if project is None:
                raise ProjectNotFoundError(
                    f"Project not found: {query.project_id!r}."
                )
            return ProjectApplicationMapper.to_project_result(project)


class GetProjectBySlugUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetProjectBySlugQuery) -> ProjectResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            project = await repository.get_by_slug(query.slug)
            if project is None:
                raise ProjectNotFoundError(
                    f"Project not found: {query.slug!r}."
                )
            return ProjectApplicationMapper.to_project_result(project)


class ListProjectsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: ListProjectsQuery) -> ProjectListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_projects(page_request)
            return ProjectApplicationMapper.to_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )
