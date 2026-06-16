from modules.search.application.dto.search_results import SearchListResult
from modules.search.presentation.public.responses.public_search_responses import (
    PublicSearchListResponse,
    PublicSearchResultResponse,
)


class PublicSearchPresentationMapper:
    @staticmethod
    def to_search_list_response(result: SearchListResult) -> PublicSearchListResponse:
        return PublicSearchListResponse(
            items=[
                PublicSearchResultResponse(
                    id=item.id,
                    content_type=item.content_type,
                    title=item.title,
                    slug=item.slug,
                    excerpt_or_summary=item.excerpt_or_summary,
                    rank=item.rank,
                    is_featured=item.is_featured,
                    published_at=item.published_at,
                    cover_media_id=item.cover_media_id,
                )
                for item in result.items
            ],
            page=result.page,
            page_size=result.page_size,
            total=result.total,
            pages=result.pages,
        )
