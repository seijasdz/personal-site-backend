from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from modules.search.application.dto.search_results import SearchListResult
from modules.search.application.mappers.search_application_mapper import (
    SearchApplicationMapper,
)
from modules.search.application.queries.search_queries import SearchArchitectureQuery
from modules.search.domain.repositories.search_repositories import (
    ArchitectureSearchRepository,
)

RepositoryFactory = Callable[[object], ArchitectureSearchRepository]


class SearchArchitectureUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: SearchArchitectureQuery) -> SearchListResult:
        criteria = SearchApplicationMapper.to_criteria_from_architecture_query(query)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.search(criteria)
            return SearchApplicationMapper.to_search_list_result(page)
