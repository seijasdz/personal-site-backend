from typing import Annotated

from fastapi import APIRouter, Depends, Query

from modules.certifications.application.queries.public_certification_queries import (
    ListPublicCertificationsQuery,
)
from modules.certifications.application.use_cases.public_certification_use_cases import (
    ListPublicCertificationsUseCase,
)
from modules.certifications.presentation.public.dependencies.public_certification_dependencies import (  # noqa: E501
    get_list_public_certifications_use_case,
)
from modules.certifications.presentation.public.mappers.public_certification_presentation_mapper import (  # noqa: E501
    PublicCertificationPresentationMapper,
)
from modules.certifications.presentation.public.responses.public_certification_responses import (  # noqa: E501
    PublicCertificationListResponse,
)

router = APIRouter(prefix="/public/certifications", tags=["public-certifications"])


@router.get("", response_model=PublicCertificationListResponse)
async def list_public_certifications(
    use_case: Annotated[
        ListPublicCertificationsUseCase,
        Depends(get_list_public_certifications_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    featured: Annotated[bool | None, Query()] = None,
) -> PublicCertificationListResponse:
    result = await use_case.execute(
        ListPublicCertificationsQuery(
            page=page,
            page_size=page_size,
            featured=featured,
        )
    )
    return PublicCertificationPresentationMapper.to_list_response(result)
