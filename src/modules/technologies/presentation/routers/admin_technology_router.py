from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from modules.auth.presentation.models.current_user import CurrentUser
from modules.technologies.application.queries.technology_queries import (
    GetTechnologyQuery,
    ListTechnologiesQuery,
)
from modules.technologies.application.use_cases.create_technology_use_case import (
    CreateTechnologyUseCase,
)
from modules.technologies.application.use_cases.delete_technology_use_case import (
    DeleteTechnologyUseCase,
)
from modules.technologies.application.use_cases.technology_query_use_cases import (
    GetTechnologyUseCase,
    ListTechnologiesUseCase,
)
from modules.technologies.application.use_cases.update_technology_use_case import (
    UpdateTechnologyUseCase,
)
from modules.technologies.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.technologies.presentation.dependencies.technology_dependencies import (
    get_create_technology_use_case,
    get_delete_technology_use_case,
    get_get_technology_use_case,
    get_list_technologies_use_case,
    get_update_technology_use_case,
)
from modules.technologies.presentation.mappers.technology_presentation_mapper import (
    TechnologyPresentationMapper,
)
from modules.technologies.presentation.requests.technology_requests import (
    CreateTechnologyRequest,
    UpdateTechnologyRequest,
)
from modules.technologies.presentation.responses.technology_responses import (
    TechnologyListResponse,
    TechnologyResponse,
)

router = APIRouter(prefix="/admin/technologies", tags=["admin-technologies"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=TechnologyResponse,
)
async def create_technology(
    request: CreateTechnologyRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        CreateTechnologyUseCase,
        Depends(get_create_technology_use_case),
    ],
) -> TechnologyResponse:
    result = await use_case.execute(
        TechnologyPresentationMapper.to_create_command(
            request,
            actor_id=current_user.id,
        )
    )
    return TechnologyPresentationMapper.to_technology_response(result)


@router.get("", response_model=TechnologyListResponse)
async def list_technologies(
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        ListTechnologiesUseCase,
        Depends(get_list_technologies_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> TechnologyListResponse:
    _ = current_user
    result = await use_case.execute(
        ListTechnologiesQuery(page=page, page_size=page_size)
    )
    return TechnologyPresentationMapper.to_list_response(result)


@router.get("/{technology_id}", response_model=TechnologyResponse)
async def get_technology(
    technology_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[GetTechnologyUseCase, Depends(get_get_technology_use_case)],
) -> TechnologyResponse:
    _ = current_user
    result = await use_case.execute(GetTechnologyQuery(technology_id=technology_id))
    return TechnologyPresentationMapper.to_technology_response(result)


@router.patch("/{technology_id}", response_model=TechnologyResponse)
async def update_technology(
    technology_id: UUID,
    request: UpdateTechnologyRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        UpdateTechnologyUseCase,
        Depends(get_update_technology_use_case),
    ],
) -> TechnologyResponse:
    result = await use_case.execute(
        TechnologyPresentationMapper.to_update_command(
            technology_id,
            request,
            actor_id=current_user.id,
        )
    )
    return TechnologyPresentationMapper.to_technology_response(result)


@router.delete("/{technology_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_technology(
    technology_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        DeleteTechnologyUseCase,
        Depends(get_delete_technology_use_case),
    ],
) -> None:
    await use_case.execute(
        TechnologyPresentationMapper.to_delete_command(
            technology_id,
            actor_id=current_user.id,
        )
    )
