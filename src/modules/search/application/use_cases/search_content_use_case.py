from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from modules.observability.application.hooks.performance_timing import (
    measure_duration_async,
)
from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)
from modules.search.application.dto.search_results import SearchListResult
from modules.search.application.mappers.search_application_mapper import (
    SearchApplicationMapper,
)
from modules.search.application.queries.search_queries import SearchContentQuery
from modules.search.domain.repositories.search_repositories import SearchRepository

RepositoryFactory = Callable[[object], SearchRepository]


class SearchContentUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        performance_monitor: PerformanceMonitorPort,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._performance_monitor = performance_monitor

    async def execute(self, query: SearchContentQuery) -> SearchListResult:
        async with measure_duration_async(
            self._performance_monitor,
            "search.content",
        ):
            criteria = SearchApplicationMapper.to_criteria_from_content_query(query)
            async with self._unit_of_work_factory() as unit_of_work:
                repository = self._repository_factory(unit_of_work.session)
                page = await repository.search(criteria)
                return SearchApplicationMapper.to_search_list_result(page)
