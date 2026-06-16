from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.architecture.application.dto.public_architecture_entry_results import (
    PublicArchitectureEntryListResult,
    PublicArchitectureEntryResult,
)
from modules.architecture.application.exceptions.architecture_application_errors import (  # noqa: E501
    ArchitectureEntryNotFoundError,
)
from modules.architecture.application.mappers.public_architecture_entry_application_mapper import (  # noqa: E501
    PublicArchitectureEntryApplicationMapper,
)
from modules.architecture.application.queries.public_architecture_entry_queries import (
    GetPublicArchitectureEntryBySlugQuery,
    ListPublicArchitectureEntriesQuery,
)
from modules.architecture.domain.repositories.public_architecture_entry_read_repository import (  # noqa: E501
    PublicArchitectureEntryReadRepository,
)

RepositoryFactory = Callable[[object], PublicArchitectureEntryReadRepository]


class ListPublicArchitectureEntriesUseCase:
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
        query: ListPublicArchitectureEntriesQuery,
    ) -> PublicArchitectureEntryListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        filters = PublicArchitectureEntryApplicationMapper.to_list_filters(
            featured=query.featured
        )
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_published(page_request, filters)
            return PublicArchitectureEntryApplicationMapper.to_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )


class GetPublicArchitectureEntryBySlugUseCase:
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
        query: GetPublicArchitectureEntryBySlugQuery,
    ) -> PublicArchitectureEntryResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            entry = await repository.get_published_by_slug(query.slug)
            if entry is None:
                raise ArchitectureEntryNotFoundError(
                    f"Architecture entry not found: {query.slug!r}."
                )
            return PublicArchitectureEntryApplicationMapper.to_detail_result(entry)
