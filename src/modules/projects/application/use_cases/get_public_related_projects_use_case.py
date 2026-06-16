from __future__ import annotations

from modules.projects.application.queries.public_project_queries import (
    GetPublicProjectBySlugQuery,
    GetPublicRelatedProjectsQuery,
)
from modules.search.application.dto.discovery_results import RelatedContentListResult
from modules.search.application.mappers.discovery_application_mapper import (
    DiscoveryApplicationMapper,
)
from modules.search.application.queries.discovery_queries import GetRelatedProjectsQuery
from modules.search.application.use_cases.get_related_projects_use_case import (
    GetRelatedProjectsUseCase,
)
from modules.projects.application.use_cases.public_project_use_cases import (
    GetPublicProjectBySlugUseCase,
)


class GetPublicRelatedProjectsUseCase:
    def __init__(
        self,
        *,
        get_public_project_by_slug_use_case: GetPublicProjectBySlugUseCase,
        get_related_projects_use_case: GetRelatedProjectsUseCase,
    ) -> None:
        self._get_public_project_by_slug_use_case = get_public_project_by_slug_use_case
        self._get_related_projects_use_case = get_related_projects_use_case

    async def execute(
        self,
        query: GetPublicRelatedProjectsQuery,
    ) -> RelatedContentListResult:
        project = await self._get_public_project_by_slug_use_case.execute(
            GetPublicProjectBySlugQuery(slug=query.slug)
        )
        limit = DiscoveryApplicationMapper.resolve_limit(query.limit)
        return await self._get_related_projects_use_case.execute(
            GetRelatedProjectsQuery(project_id=project.id, limit=limit)
        )
