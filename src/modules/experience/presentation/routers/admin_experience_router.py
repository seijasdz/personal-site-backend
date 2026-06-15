from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from modules.auth.presentation.models.current_user import CurrentUser
from modules.experience.application.queries.experience_queries import (
    GetExperienceEntryQuery,
    ListExperienceEntriesQuery,
)
from modules.experience.application.use_cases.create_experience_entry_use_case import (
    CreateExperienceEntryUseCase,
)
from modules.experience.application.use_cases.delete_experience_entry_use_case import (
    DeleteExperienceEntryUseCase,
)
from modules.experience.application.use_cases.experience_query_use_cases import (
    GetExperienceEntryUseCase,
    ListExperienceEntriesUseCase,
)
from modules.experience.application.use_cases.update_experience_entry_use_case import (
    UpdateExperienceEntryUseCase,
)
from modules.experience.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.experience.presentation.dependencies.experience_dependencies import (
    get_create_experience_entry_use_case,
    get_delete_experience_entry_use_case,
    get_get_experience_entry_use_case,
    get_list_experience_entries_use_case,
    get_update_experience_entry_use_case,
)
from modules.experience.presentation.mappers.experience_presentation_mapper import (
    ExperiencePresentationMapper,
)
from modules.experience.presentation.requests.experience_requests import (
    CreateExperienceRequest,
    UpdateExperienceRequest,
)
from modules.experience.presentation.responses.experience_responses import (
    ExperienceListResponse,
    ExperienceResponse,
)

router = APIRouter(prefix="/admin/experiences", tags=["admin-experiences"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=ExperienceResponse,
)
async def create_experience(
    request: CreateExperienceRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        CreateExperienceEntryUseCase,
        Depends(get_create_experience_entry_use_case),
    ],
) -> ExperienceResponse:
    result = await use_case.execute(
        ExperiencePresentationMapper.to_create_command(
            request,
            actor_id=current_user.id,
        )
    )
    return ExperiencePresentationMapper.to_experience_response(result)


@router.get("", response_model=ExperienceListResponse)
async def list_experiences(
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        ListExperienceEntriesUseCase,
        Depends(get_list_experience_entries_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ExperienceListResponse:
    _ = current_user
    result = await use_case.execute(
        ListExperienceEntriesQuery(page=page, page_size=page_size)
    )
    return ExperiencePresentationMapper.to_list_response(result)


@router.get("/{experience_id}", response_model=ExperienceResponse)
async def get_experience(
    experience_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        GetExperienceEntryUseCase,
        Depends(get_get_experience_entry_use_case),
    ],
) -> ExperienceResponse:
    _ = current_user
    result = await use_case.execute(
        GetExperienceEntryQuery(experience_id=experience_id)
    )
    return ExperiencePresentationMapper.to_experience_response(result)


@router.patch("/{experience_id}", response_model=ExperienceResponse)
async def update_experience(
    experience_id: UUID,
    request: UpdateExperienceRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        UpdateExperienceEntryUseCase,
        Depends(get_update_experience_entry_use_case),
    ],
) -> ExperienceResponse:
    result = await use_case.execute(
        ExperiencePresentationMapper.to_update_command(
            experience_id,
            request,
            actor_id=current_user.id,
        )
    )
    return ExperiencePresentationMapper.to_experience_response(result)


@router.delete("/{experience_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_experience(
    experience_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        DeleteExperienceEntryUseCase,
        Depends(get_delete_experience_entry_use_case),
    ],
) -> None:
    await use_case.execute(
        ExperiencePresentationMapper.to_delete_command(
            experience_id,
            actor_id=current_user.id,
        )
    )
