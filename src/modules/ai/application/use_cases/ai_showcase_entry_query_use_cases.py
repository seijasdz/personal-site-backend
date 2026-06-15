from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.ai.application.dto.ai_showcase_entry_results import (
    AiShowcaseEntryListResult,
    AiShowcaseEntryResult,
)
from modules.ai.application.exceptions.ai_showcase_application_errors import (  # noqa: E501
    AiShowcaseEntryNotFoundError,
)
from modules.ai.application.mappers.ai_showcase_application_mapper import (
    AiShowcaseApplicationMapper,
)
from modules.ai.application.queries.ai_showcase_entry_queries import (
    GetAiShowcaseEntryBySlugQuery,
    GetAiShowcaseEntryQuery,
    ListAiShowcaseEntriesQuery,
)
from modules.ai.domain.repositories.ai_showcase_entry_repository import (
    AiShowcaseEntryRepository,
)

RepositoryFactory = Callable[[object], AiShowcaseEntryRepository]


class GetAiShowcaseEntryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetAiShowcaseEntryQuery) -> AiShowcaseEntryResult:  # noqa: E501
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            ai_showcase_entry = await repository.get_by_id(query.ai_showcase_entry_id)
            if ai_showcase_entry is None:
                raise AiShowcaseEntryNotFoundError(
                    "AI showcase entry not found: "
                    f"{query.ai_showcase_entry_id!r}."
                )
            return AiShowcaseApplicationMapper.to_ai_showcase_entry_result(
                ai_showcase_entry
            )


class GetAiShowcaseEntryBySlugUseCase:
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
        query: GetAiShowcaseEntryBySlugQuery,
    ) -> AiShowcaseEntryResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            ai_showcase_entry = await repository.get_by_slug(query.slug)
            if ai_showcase_entry is None:
                raise AiShowcaseEntryNotFoundError(
                    f"AI showcase entry not found: {query.slug!r}."
                )
            return AiShowcaseApplicationMapper.to_ai_showcase_entry_result(
                ai_showcase_entry
            )


class ListAiShowcaseEntriesUseCase:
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
        query: ListAiShowcaseEntriesQuery,
    ) -> AiShowcaseEntryListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_ai_showcase_entries(page_request)
            return AiShowcaseApplicationMapper.to_entry_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )
