from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.ai.application.dto.public_ai_showcase_entry_results import (
    PublicAiShowcaseEntryListResult,
    PublicAiShowcaseEntryResult,
)
from modules.ai.application.exceptions.ai_showcase_application_errors import (
    AiShowcaseEntryNotFoundError,
)
from modules.ai.application.mappers.public_ai_showcase_entry_application_mapper import (  # noqa: E501
    PublicAiShowcaseEntryApplicationMapper,
)
from modules.ai.application.queries.public_ai_showcase_entry_queries import (
    GetPublicAiShowcaseEntryBySlugQuery,
    ListPublicAiShowcaseEntriesQuery,
)
from modules.ai.domain.repositories.public_ai_showcase_entry_read_repository import (
    PublicAiShowcaseEntryReadRepository,
)

RepositoryFactory = Callable[[object], PublicAiShowcaseEntryReadRepository]


class ListPublicAiShowcaseEntriesUseCase:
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
        query: ListPublicAiShowcaseEntriesQuery,
    ) -> PublicAiShowcaseEntryListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        filters = PublicAiShowcaseEntryApplicationMapper.to_list_filters(
            featured=query.featured
        )
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_published(page_request, filters)
            return PublicAiShowcaseEntryApplicationMapper.to_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )


class GetPublicAiShowcaseEntryBySlugUseCase:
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
        query: GetPublicAiShowcaseEntryBySlugQuery,
    ) -> PublicAiShowcaseEntryResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            entry = await repository.get_published_by_slug(query.slug)
            if entry is None:
                raise AiShowcaseEntryNotFoundError(
                    f"AI showcase entry not found: {query.slug!r}."
                )
            return PublicAiShowcaseEntryApplicationMapper.to_detail_result(entry)
