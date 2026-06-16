from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.search.application.dto.discovery_results import RelatedContentListResult
from modules.search.application.mappers.discovery_application_mapper import (
    DiscoveryApplicationMapper,
    validate_architecture_query,
)
from modules.search.application.queries.discovery_queries import (
    GetRelatedArchitectureEntriesQuery,
)
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.repositories.discovery_repositories import (
    ArchitectureDiscoveryRepository,
)
from modules.search.domain.services.discovery_resolvers import RelatedContentResolver

RepositoryFactory = Callable[[object], ArchitectureDiscoveryRepository]


class GetRelatedArchitectureEntriesUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        related_content_resolver: RelatedContentResolver | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._related_content_resolver = (
            related_content_resolver or RelatedContentResolver()
        )
        self._clock = clock or SystemClock()

    async def execute(
        self,
        query: GetRelatedArchitectureEntriesQuery,
    ) -> RelatedContentListResult:
        limit = validate_architecture_query(query)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            manual_results = await repository.get_manual_related_entries(
                query.architecture_entry_id,
                limit=limit,
            )
            candidates = []
            if not manual_results:
                candidates = await repository.get_similar_entry_candidates(
                    query.architecture_entry_id,
                    limit=limit * 2,
                )
            results = self._related_content_resolver.resolve(
                manual_results=manual_results,
                candidates=candidates,
                content_type=SearchContentType.ARCHITECTURE,
                limit=limit,
                reference_time=self._clock.now(),
            )
            return DiscoveryApplicationMapper.to_related_content_list_result(results)
