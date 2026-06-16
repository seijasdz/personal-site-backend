from typing import Annotated

from fastapi import APIRouter, Depends, Query

from modules.search.application.queries.public_search_queries import PublicSearchQuery
from modules.search.application.use_cases.public_search_use_case import (
    PublicSearchUseCase,
)
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.presentation.public.dependencies.public_search_dependencies import (
    get_public_search_use_case,
)
from modules.search.presentation.public.mappers.public_search_presentation_mapper import (  # noqa: E501
    PublicSearchPresentationMapper,
)
from modules.search.presentation.public.responses.public_search_responses import (
    PublicSearchListResponse,
)

router = APIRouter(prefix="/public/search", tags=["public-search"])


@router.get("", response_model=PublicSearchListResponse)
async def public_search(
    use_case: Annotated[PublicSearchUseCase, Depends(get_public_search_use_case)],
    q: Annotated[str, Query(min_length=1)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    content_types: Annotated[list[SearchContentType] | None, Query()] = None,
    featured_only: Annotated[bool, Query()] = False,
) -> PublicSearchListResponse:
    normalized_types = tuple(content_types) if content_types else None
    result = await use_case.execute(
        PublicSearchQuery(
            query=q,
            page=page,
            page_size=page_size,
            content_types=normalized_types,
            featured_only=featured_only,
        )
    )
    return PublicSearchPresentationMapper.to_search_list_response(result)
