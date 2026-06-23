from typing import Annotated

from fastapi import APIRouter, Depends, Query

from modules.technologies.application.queries.public_technology_queries import (
    GetPublicTechnologyBySlugQuery,
    ListPublicTechnologiesQuery,
)
from modules.technologies.application.use_cases.public_technology_use_cases import (
    GetPublicTechnologyBySlugUseCase,
    ListPublicTechnologiesUseCase,
)
from modules.technologies.presentation.public.dependencies.public_technology_dependencies import (  # noqa: E501
    get_get_public_technology_by_slug_use_case,
    get_list_public_technologies_use_case,
)
from modules.technologies.presentation.public.mappers.public_technology_presentation_mapper import (  # noqa: E501
    PublicTechnologyPresentationMapper,
)
from modules.technologies.presentation.public.responses.public_technology_responses import (  # noqa: E501
    PublicTechnologyListResponse,
    PublicTechnologyResponse,
)

router = APIRouter(prefix="/public/technologies", tags=["public-technologies"])


@router.get("", response_model=PublicTechnologyListResponse)
async def list_public_technologies(
    use_case: Annotated[
        ListPublicTechnologiesUseCase,
        Depends(get_list_public_technologies_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PublicTechnologyListResponse:
    result = await use_case.execute(
        ListPublicTechnologiesQuery(page=page, page_size=page_size)
    )
    return PublicTechnologyPresentationMapper.to_list_response(result)


@router.get("/{slug}", response_model=PublicTechnologyResponse)
async def get_public_technology_by_slug(
    slug: str,
    use_case: Annotated[
        GetPublicTechnologyBySlugUseCase,
        Depends(get_get_public_technology_by_slug_use_case),
    ],
) -> PublicTechnologyResponse:
    result = await use_case.execute(GetPublicTechnologyBySlugQuery(slug=slug))
    return PublicTechnologyPresentationMapper.to_technology_response(result)
