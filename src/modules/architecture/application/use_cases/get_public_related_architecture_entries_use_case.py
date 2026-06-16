from __future__ import annotations

from modules.architecture.application.queries.public_architecture_entry_queries import (
    GetPublicArchitectureEntryBySlugQuery,
    GetPublicRelatedArchitectureEntriesQuery,
)
from modules.architecture.application.use_cases.public_architecture_entry_use_cases import (  # noqa: E501
    GetPublicArchitectureEntryBySlugUseCase,
)
from modules.search.application.dto.discovery_results import RelatedContentListResult
from modules.search.application.mappers.discovery_application_mapper import (
    DiscoveryApplicationMapper,
)
from modules.search.application.queries.discovery_queries import (
    GetRelatedArchitectureEntriesQuery,
)
from modules.search.application.use_cases.get_related_architecture_entries_use_case import (  # noqa: E501
    GetRelatedArchitectureEntriesUseCase,
)


class GetPublicRelatedArchitectureEntriesUseCase:
    def __init__(
        self,
        *,
        get_public_entry_by_slug_use_case: GetPublicArchitectureEntryBySlugUseCase,
        get_related_entries_use_case: GetRelatedArchitectureEntriesUseCase,
    ) -> None:
        self._get_public_entry_by_slug_use_case = get_public_entry_by_slug_use_case
        self._get_related_entries_use_case = get_related_entries_use_case

    async def execute(
        self,
        query: GetPublicRelatedArchitectureEntriesQuery,
    ) -> RelatedContentListResult:
        entry = await self._get_public_entry_by_slug_use_case.execute(
            GetPublicArchitectureEntryBySlugQuery(slug=query.slug)
        )
        limit = DiscoveryApplicationMapper.resolve_limit(query.limit)
        return await self._get_related_entries_use_case.execute(
            GetRelatedArchitectureEntriesQuery(
                architecture_entry_id=entry.id,
                limit=limit,
            )
        )
