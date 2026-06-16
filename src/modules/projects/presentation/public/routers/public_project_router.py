from typing import Annotated

from fastapi import APIRouter, Depends, Query

from modules.projects.application.queries.public_project_queries import (
    GetPublicProjectBySlugQuery,
    GetPublicRelatedProjectsQuery,
    ListPublicProjectsQuery,
)
from modules.projects.application.use_cases.get_public_related_projects_use_case import (
    GetPublicRelatedProjectsUseCase,
)
from modules.projects.application.use_cases.public_project_use_cases import (
    GetPublicProjectBySlugUseCase,
    ListPublicProjectsUseCase,
)
from modules.projects.presentation.public.dependencies.public_project_dependencies import (  # noqa: E501
    get_get_public_project_by_slug_use_case,
    get_get_public_related_projects_use_case,
    get_list_public_projects_use_case,
)
from modules.projects.presentation.public.mappers.public_project_presentation_mapper import (  # noqa: E501
    PublicProjectPresentationMapper,
)
from modules.projects.presentation.public.responses.public_project_responses import (
    PublicProjectListResponse,
    PublicProjectResponse,
)
from modules.search.presentation.public.responses.public_related_content_responses import (  # noqa: E501
    PublicRelatedContentListResponse,
)
from shared.domain.enums.project_type import ProjectType

router = APIRouter(prefix="/public/projects", tags=["public-projects"])


@router.get("", response_model=PublicProjectListResponse)
async def list_public_projects(
    use_case: Annotated[
        ListPublicProjectsUseCase,
        Depends(get_list_public_projects_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    featured: Annotated[bool | None, Query()] = None,
    project_type: Annotated[ProjectType | None, Query()] = None,
) -> PublicProjectListResponse:
    result = await use_case.execute(
        ListPublicProjectsQuery(
            page=page,
            page_size=page_size,
            featured=featured,
            project_type=project_type,
        )
    )
    return PublicProjectPresentationMapper.to_list_response(result)


@router.get("/{slug}/related", response_model=PublicRelatedContentListResponse)
async def get_public_related_projects(
    slug: str,
    use_case: Annotated[
        GetPublicRelatedProjectsUseCase,
        Depends(get_get_public_related_projects_use_case),
    ],
    limit: Annotated[int, Query(ge=1, le=10)] = 5,
) -> PublicRelatedContentListResponse:
    result = await use_case.execute(
        GetPublicRelatedProjectsQuery(slug=slug, limit=limit)
    )
    return PublicProjectPresentationMapper.to_related_content_response(result)


@router.get("/{slug}", response_model=PublicProjectResponse)
async def get_public_project_by_slug(
    slug: str,
    use_case: Annotated[
        GetPublicProjectBySlugUseCase,
        Depends(get_get_public_project_by_slug_use_case),
    ],
) -> PublicProjectResponse:
    result = await use_case.execute(GetPublicProjectBySlugQuery(slug=slug))
    return PublicProjectPresentationMapper.to_project_response(result)
