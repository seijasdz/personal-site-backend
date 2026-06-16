from typing import Annotated

from fastapi import APIRouter, Depends, Query

from modules.ai.application.queries.public_ai_showcase_entry_queries import (
    GetPublicAiShowcaseEntryBySlugQuery,
    GetPublicRelatedAiShowcaseEntriesQuery,
    ListPublicAiShowcaseEntriesQuery,
)
from modules.ai.application.use_cases.get_public_related_ai_showcase_entries_use_case import (  # noqa: E501
    GetPublicRelatedAiShowcaseEntriesUseCase,
)
from modules.ai.application.use_cases.public_ai_showcase_entry_use_cases import (
    GetPublicAiShowcaseEntryBySlugUseCase,
    ListPublicAiShowcaseEntriesUseCase,
)
from modules.ai.presentation.public.dependencies.public_ai_showcase_dependencies import (  # noqa: E501
    get_get_public_ai_showcase_entry_by_slug_use_case,
    get_get_public_related_ai_showcase_entries_use_case,
    get_list_public_ai_showcase_entries_use_case,
)
from modules.ai.presentation.public.mappers.public_ai_showcase_entry_presentation_mapper import (  # noqa: E501
    PublicAiShowcaseEntryPresentationMapper,
)
from modules.ai.presentation.public.responses.public_ai_showcase_entry_responses import (  # noqa: E501
    PublicAiShowcaseEntryListResponse,
    PublicAiShowcaseEntryResponse,
)
from modules.search.presentation.public.responses.public_related_content_responses import (  # noqa: E501
    PublicRelatedContentListResponse,
)

router = APIRouter(prefix="/public/ai", tags=["public-ai"])


@router.get("", response_model=PublicAiShowcaseEntryListResponse)
async def list_public_ai_showcase_entries(
    use_case: Annotated[
        ListPublicAiShowcaseEntriesUseCase,
        Depends(get_list_public_ai_showcase_entries_use_case),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    featured: Annotated[bool | None, Query()] = None,
) -> PublicAiShowcaseEntryListResponse:
    result = await use_case.execute(
        ListPublicAiShowcaseEntriesQuery(
            page=page,
            page_size=page_size,
            featured=featured,
        )
    )
    return PublicAiShowcaseEntryPresentationMapper.to_list_response(result)


@router.get("/{slug}/related", response_model=PublicRelatedContentListResponse)
async def get_public_related_ai_showcase_entries(
    slug: str,
    use_case: Annotated[
        GetPublicRelatedAiShowcaseEntriesUseCase,
        Depends(get_get_public_related_ai_showcase_entries_use_case),
    ],
    limit: Annotated[int, Query(ge=1, le=10)] = 5,
) -> PublicRelatedContentListResponse:
    result = await use_case.execute(
        GetPublicRelatedAiShowcaseEntriesQuery(slug=slug, limit=limit)
    )
    return PublicAiShowcaseEntryPresentationMapper.to_related_content_response(result)


@router.get("/{slug}", response_model=PublicAiShowcaseEntryResponse)
async def get_public_ai_showcase_entry_by_slug(
    slug: str,
    use_case: Annotated[
        GetPublicAiShowcaseEntryBySlugUseCase,
        Depends(get_get_public_ai_showcase_entry_by_slug_use_case),
    ],
) -> PublicAiShowcaseEntryResponse:
    result = await use_case.execute(
        GetPublicAiShowcaseEntryBySlugQuery(slug=slug)
    )
    return PublicAiShowcaseEntryPresentationMapper.to_entry_response(result)
