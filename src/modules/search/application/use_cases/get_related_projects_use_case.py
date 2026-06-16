from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.observability.application.hooks.performance_timing import (
    measure_duration_async,
)
from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)
from modules.search.application.dto.discovery_results import RelatedContentListResult
from modules.search.application.mappers.discovery_application_mapper import (
    DiscoveryApplicationMapper,
    validate_projects_query,
)
from modules.search.application.queries.discovery_queries import GetRelatedProjectsQuery
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.repositories.discovery_repositories import (
    ProjectDiscoveryRepository,
)
from modules.search.domain.services.discovery_resolvers import RelatedContentResolver

RepositoryFactory = Callable[[object], ProjectDiscoveryRepository]


class GetRelatedProjectsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        related_content_resolver: RelatedContentResolver | None = None,
        clock: Clock | None = None,
        performance_monitor: PerformanceMonitorPort,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._related_content_resolver = (
            related_content_resolver or RelatedContentResolver()
        )
        self._clock = clock or SystemClock()
        self._performance_monitor = performance_monitor

    async def execute(self, query: GetRelatedProjectsQuery) -> RelatedContentListResult:
        async with measure_duration_async(
            self._performance_monitor,
            "discovery.related_projects",
        ):
            limit = validate_projects_query(query)
            async with self._unit_of_work_factory() as unit_of_work:
                repository = self._repository_factory(unit_of_work.session)
                manual_results = await repository.get_manual_related_projects(
                    query.project_id,
                    limit=limit,
                )
                candidates = []
                if not manual_results:
                    candidates = await repository.get_similar_project_candidates(
                        query.project_id,
                        limit=limit * 2,
                    )
                results = self._related_content_resolver.resolve(
                    manual_results=manual_results,
                    candidates=candidates,
                    content_type=SearchContentType.PROJECT,
                    limit=limit,
                    reference_time=self._clock.now(),
                )
                return DiscoveryApplicationMapper.to_related_content_list_result(
                    results
                )
