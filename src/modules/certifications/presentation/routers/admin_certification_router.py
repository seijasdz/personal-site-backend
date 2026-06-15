from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from modules.auth.presentation.models.current_user import CurrentUser
from modules.certifications.application.queries.certification_queries import (
    GetCertificationQuery,
    ListCertificationsQuery,
)
from modules.certifications.application.use_cases.certification_query_use_cases import (
    GetCertificationUseCase,
    ListCertificationsUseCase,
)
from modules.certifications.application.use_cases.create_certification_use_case import (
    CreateCertificationUseCase,
)
from modules.certifications.application.use_cases.delete_certification_use_case import (
    DeleteCertificationUseCase,
)
from modules.certifications.application.use_cases.update_certification_use_case import (
    UpdateCertificationUseCase,
)
from modules.certifications.presentation.dependencies.authorization import (
    require_content_access,
)
from modules.certifications.presentation.dependencies.certification_dependencies import (  # noqa: E501
    get_create_certification_use_case,
    get_delete_certification_use_case,
    get_get_certification_use_case,
    get_list_certifications_use_case,
    get_update_certification_use_case,
)
from modules.certifications.presentation.mappers.certification_presentation_mapper import (  # noqa: E501
    CertificationPresentationMapper,
)
from modules.certifications.presentation.requests.certification_requests import (
    CreateCertificationRequest,
    UpdateCertificationRequest,
)
from modules.certifications.presentation.responses.certification_responses import (
    CertificationListResponse,
    CertificationResponse,
)

router = APIRouter(prefix="/admin/certifications", tags=["admin-certifications"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=CertificationResponse,
)
async def create_certification(
    request: CreateCertificationRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        CreateCertificationUseCase,
        Depends(get_create_certification_use_case),
    ],
) -> CertificationResponse:
    result = await use_case.execute(
        CertificationPresentationMapper.to_create_command(
            request,
            actor_id=current_user.id,
        )
    )
    return CertificationPresentationMapper.to_certification_response(result)


@router.get("", response_model=CertificationListResponse)
async def list_certifications(
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        ListCertificationsUseCase,
        Depends(get_list_certifications_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> CertificationListResponse:
    _ = current_user
    result = await use_case.execute(
        ListCertificationsQuery(page=page, page_size=page_size)
    )
    return CertificationPresentationMapper.to_list_response(result)


@router.get("/{certification_id}", response_model=CertificationResponse)
async def get_certification(
    certification_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        GetCertificationUseCase,
        Depends(get_get_certification_use_case),
    ],
) -> CertificationResponse:
    _ = current_user
    result = await use_case.execute(
        GetCertificationQuery(certification_id=certification_id)
    )
    return CertificationPresentationMapper.to_certification_response(result)


@router.patch("/{certification_id}", response_model=CertificationResponse)
async def update_certification(
    certification_id: UUID,
    request: UpdateCertificationRequest,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        UpdateCertificationUseCase,
        Depends(get_update_certification_use_case),
    ],
) -> CertificationResponse:
    result = await use_case.execute(
        CertificationPresentationMapper.to_update_command(
            certification_id,
            request,
            actor_id=current_user.id,
        )
    )
    return CertificationPresentationMapper.to_certification_response(result)


@router.delete("/{certification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_certification(
    certification_id: UUID,
    current_user: Annotated[CurrentUser, Depends(require_content_access)],
    use_case: Annotated[
        DeleteCertificationUseCase,
        Depends(get_delete_certification_use_case),
    ],
) -> None:
    await use_case.execute(
        CertificationPresentationMapper.to_delete_command(
            certification_id,
            actor_id=current_user.id,
        )
    )
