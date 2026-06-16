from __future__ import annotations

from modules.ai.application.queries.public_ai_showcase_entry_queries import (
    GetPublicAiShowcaseEntryBySlugQuery,
    GetPublicRelatedAiShowcaseEntriesQuery,
)
from modules.ai.application.use_cases.public_ai_showcase_entry_use_cases import (
    GetPublicAiShowcaseEntryBySlugUseCase,
)
from modules.search.application.dto.discovery_results import RelatedContentListResult
from modules.search.application.mappers.discovery_application_mapper import (
    DiscoveryApplicationMapper,
)
from modules.search.application.queries.discovery_queries import (
    GetRelatedAiShowcaseEntriesQuery,
)
from modules.search.application.use_cases.get_related_ai_showcase_entries_use_case import (  # noqa: E501
    GetRelatedAiShowcaseEntriesUseCase,
)


class GetPublicRelatedAiShowcaseEntriesUseCase:
    def __init__(
        self,
        *,
        get_public_entry_by_slug_use_case: GetPublicAiShowcaseEntryBySlugUseCase,
        get_related_entries_use_case: GetRelatedAiShowcaseEntriesUseCase,
    ) -> None:
        self._get_public_entry_by_slug_use_case = get_public_entry_by_slug_use_case
        self._get_related_entries_use_case = get_related_entries_use_case

    async def execute(
        self,
        query: GetPublicRelatedAiShowcaseEntriesQuery,
    ) -> RelatedContentListResult:
        entry = await self._get_public_entry_by_slug_use_case.execute(
            GetPublicAiShowcaseEntryBySlugQuery(slug=query.slug)
        )
        limit = DiscoveryApplicationMapper.resolve_limit(query.limit)
        return await self._get_related_entries_use_case.execute(
            GetRelatedAiShowcaseEntriesQuery(
                ai_showcase_entry_id=entry.id,
                limit=limit,
            )
        )
