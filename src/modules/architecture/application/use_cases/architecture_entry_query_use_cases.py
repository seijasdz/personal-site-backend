from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.architecture.application.dto.architecture_entry_results import (
    ArchitectureEntryListResult,
    ArchitectureEntryResult,
)
from modules.architecture.application.exceptions.architecture_application_errors import (  # noqa: E501
    ArchitectureEntryNotFoundError,
)
from modules.architecture.application.mappers.architecture_application_mapper import (
    ArchitectureApplicationMapper,
)
from modules.architecture.application.queries.architecture_entry_queries import (
    GetArchitectureEntryBySlugQuery,
    GetArchitectureEntryQuery,
    ListArchitectureEntriesQuery,
)
from modules.architecture.domain.repositories.architecture_entry_repository import (
    ArchitectureEntryRepository,
)

RepositoryFactory = Callable[[object], ArchitectureEntryRepository]


class GetArchitectureEntryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetArchitectureEntryQuery) -> ArchitectureEntryResult:  # noqa: E501
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            architecture_entry = await repository.get_by_id(query.architecture_entry_id)
            if architecture_entry is None:
                raise ArchitectureEntryNotFoundError(
                    "Architecture entry not found: "
                    f"{query.architecture_entry_id!r}."
                )
            return ArchitectureApplicationMapper.to_architecture_entry_result(
                architecture_entry
            )


class GetArchitectureEntryBySlugUseCase:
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
        query: GetArchitectureEntryBySlugQuery,
    ) -> ArchitectureEntryResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            architecture_entry = await repository.get_by_slug(query.slug)
            if architecture_entry is None:
                raise ArchitectureEntryNotFoundError(
                    f"Architecture entry not found: {query.slug!r}."
                )
            return ArchitectureApplicationMapper.to_architecture_entry_result(
                architecture_entry
            )


class ListArchitectureEntriesUseCase:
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
        query: ListArchitectureEntriesQuery,
    ) -> ArchitectureEntryListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_architecture_entries(page_request)
            return ArchitectureApplicationMapper.to_entry_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )
