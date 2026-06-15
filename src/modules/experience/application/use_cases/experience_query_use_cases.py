from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.experience.application.dto.experience_results import (
    ExperienceEntryListResult,
    ExperienceEntryResult,
)
from modules.experience.application.exceptions.experience_application_errors import (
    ExperienceNotFoundError,
)
from modules.experience.application.mappers.experience_application_mapper import (
    ExperienceApplicationMapper,
)
from modules.experience.application.queries.experience_queries import (
    GetExperienceEntryQuery,
    ListExperienceEntriesQuery,
)
from modules.experience.domain.repositories.experience_entry_repository import (
    ExperienceEntryRepository,
)

RepositoryFactory = Callable[[object], ExperienceEntryRepository]


class GetExperienceEntryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetExperienceEntryQuery) -> ExperienceEntryResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            entry = await repository.get_by_id(query.experience_id)

        if entry is None:
            raise ExperienceNotFoundError(
                f"Experience entry not found: {query.experience_id!r}."
            )

        return ExperienceApplicationMapper.to_experience_result(entry)


class ListExperienceEntriesUseCase:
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
        query: ListExperienceEntriesQuery,
    ) -> ExperienceEntryListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            paginated = await repository.list_entries(page_request)

        return ExperienceApplicationMapper.to_list_result(
            items=paginated.items,
            page=paginated.page,
            page_size=paginated.page_size,
            total=paginated.total,
            pages=paginated.pages,
        )
