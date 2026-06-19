from typing import Annotated

from fastapi import APIRouter, Depends, Query

from modules.experience.application.queries.public_experience_queries import (
    ListPublicExperiencesQuery,
)
from modules.experience.application.use_cases.public_experience_use_cases import (
    ListPublicExperiencesUseCase,
)
from modules.experience.presentation.public.dependencies.public_experience_dependencies import (  # noqa: E501
    get_list_public_experiences_use_case,
)
from modules.experience.presentation.public.mappers.public_experience_presentation_mapper import (  # noqa: E501
    PublicExperiencePresentationMapper,
)
from modules.experience.presentation.public.responses.public_experience_responses import (
    PublicExperienceListResponse,
)

router = APIRouter(prefix="/public/experiences", tags=["public-experiences"])


@router.get("", response_model=PublicExperienceListResponse)
async def list_public_experiences(
    use_case: Annotated[
        ListPublicExperiencesUseCase,
        Depends(get_list_public_experiences_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PublicExperienceListResponse:
    result = await use_case.execute(
        ListPublicExperiencesQuery(page=page, page_size=page_size)
    )
    return PublicExperiencePresentationMapper.to_list_response(result)
