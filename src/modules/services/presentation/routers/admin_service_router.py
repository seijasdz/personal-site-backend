from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from modules.auth.presentation.models.current_user import CurrentUser
from modules.services.application.queries.service_queries import (
    GetServiceQuery,
    ListServicesQuery,
)
from modules.services.application.use_cases.create_service_use_case import (
    CreateServiceUseCase,
)
from modules.services.application.use_cases.delete_service_use_case import (
    DeleteServiceUseCase,
)
from modules.services.application.use_cases.service_query_use_cases import (
    GetServiceUseCase,
    ListServicesUseCase,
)
from modules.services.application.use_cases.update_service_use_case import (
    UpdateServiceUseCase,
)
from modules.services.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.services.presentation.dependencies.service_dependencies import (
    get_create_service_use_case,
    get_delete_service_use_case,
    get_get_service_use_case,
    get_list_services_use_case,
    get_update_service_use_case,
)
from modules.services.presentation.mappers.service_presentation_mapper import (
    ServicePresentationMapper,
)
from modules.services.presentation.requests.service_requests import (
    CreateServiceRequest,
    UpdateServiceRequest,
)
from modules.services.presentation.responses.service_responses import (
    ServiceListResponse,
    ServiceResponse,
)

router = APIRouter(prefix="/admin/services", tags=["admin-services"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=ServiceResponse,
)
async def create_service(
    request: CreateServiceRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        CreateServiceUseCase,
        Depends(get_create_service_use_case),
    ],
) -> ServiceResponse:
    result = await use_case.execute(
        ServicePresentationMapper.to_create_command(
            request,
            actor_id=current_user.id,
        )
    )
    return ServicePresentationMapper.to_service_response(result)


@router.get("", response_model=ServiceListResponse)
async def list_services(
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        ListServicesUseCase,
        Depends(get_list_services_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ServiceListResponse:
    _ = current_user
    result = await use_case.execute(
        ListServicesQuery(page=page, page_size=page_size)
    )
    return ServicePresentationMapper.to_list_response(result)


@router.get("/{service_id}", response_model=ServiceResponse)
async def get_service(
    service_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[GetServiceUseCase, Depends(get_get_service_use_case)],
) -> ServiceResponse:
    _ = current_user
    result = await use_case.execute(GetServiceQuery(service_id=service_id))
    return ServicePresentationMapper.to_service_response(result)


@router.patch("/{service_id}", response_model=ServiceResponse)
async def update_service(
    service_id: UUID,
    request: UpdateServiceRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        UpdateServiceUseCase,
        Depends(get_update_service_use_case),
    ],
) -> ServiceResponse:
    result = await use_case.execute(
        ServicePresentationMapper.to_update_command(
            service_id,
            request,
            actor_id=current_user.id,
        )
    )
    return ServicePresentationMapper.to_service_response(result)


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_service(
    service_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        DeleteServiceUseCase,
        Depends(get_delete_service_use_case),
    ],
) -> None:
    await use_case.execute(
        ServicePresentationMapper.to_delete_command(
            service_id,
            actor_id=current_user.id,
        )
    )
