from typing import Annotated

from fastapi import APIRouter, Depends, Query

from modules.architecture.application.queries.public_architecture_entry_queries import (
    GetPublicArchitectureEntryBySlugQuery,
    GetPublicRelatedArchitectureEntriesQuery,
    ListPublicArchitectureEntriesQuery,
)
from modules.architecture.application.use_cases.get_public_related_architecture_entries_use_case import (  # noqa: E501
    GetPublicRelatedArchitectureEntriesUseCase,
)
from modules.architecture.application.use_cases.public_architecture_entry_use_cases import (  # noqa: E501
    GetPublicArchitectureEntryBySlugUseCase,
    ListPublicArchitectureEntriesUseCase,
)
from modules.architecture.presentation.public.dependencies.public_architecture_dependencies import (  # noqa: E501
    get_get_public_architecture_entry_by_slug_use_case,
    get_get_public_related_architecture_entries_use_case,
    get_list_public_architecture_entries_use_case,
)
from modules.architecture.presentation.public.mappers.public_architecture_entry_presentation_mapper import (  # noqa: E501
    PublicArchitectureEntryPresentationMapper,
)
from modules.architecture.presentation.public.responses.public_architecture_entry_responses import (  # noqa: E501
    PublicArchitectureEntryListResponse,
    PublicArchitectureEntryResponse,
)
from modules.search.presentation.public.responses.public_related_content_responses import (  # noqa: E501
    PublicRelatedContentListResponse,
)

router = APIRouter(prefix="/public/architecture", tags=["public-architecture"])


@router.get("", response_model=PublicArchitectureEntryListResponse)
async def list_public_architecture_entries(
    use_case: Annotated[
        ListPublicArchitectureEntriesUseCase,
        Depends(get_list_public_architecture_entries_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    featured: Annotated[bool | None, Query()] = None,
) -> PublicArchitectureEntryListResponse:
    result = await use_case.execute(
        ListPublicArchitectureEntriesQuery(
            page=page,
            page_size=page_size,
            featured=featured,
        )
    )
    return PublicArchitectureEntryPresentationMapper.to_list_response(result)


@router.get("/{slug}/related", response_model=PublicRelatedContentListResponse)
async def get_public_related_architecture_entries(
    slug: str,
    use_case: Annotated[
        GetPublicRelatedArchitectureEntriesUseCase,
        Depends(get_get_public_related_architecture_entries_use_case),
    ],
    limit: Annotated[int, Query(ge=1, le=10)] = 5,
) -> PublicRelatedContentListResponse:
    result = await use_case.execute(
        GetPublicRelatedArchitectureEntriesQuery(slug=slug, limit=limit)
    )
    return PublicArchitectureEntryPresentationMapper.to_related_content_response(result)


@router.get("/{slug}", response_model=PublicArchitectureEntryResponse)
async def get_public_architecture_entry_by_slug(
    slug: str,
    use_case: Annotated[
        GetPublicArchitectureEntryBySlugUseCase,
        Depends(get_get_public_architecture_entry_by_slug_use_case),
    ],
) -> PublicArchitectureEntryResponse:
    result = await use_case.execute(
        GetPublicArchitectureEntryBySlugQuery(slug=slug)
    )
    return PublicArchitectureEntryPresentationMapper.to_entry_response(result)
