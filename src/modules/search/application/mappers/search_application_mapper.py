from core.database.pagination import PaginatedResult
from modules.search.application.dto.search_results import (
    SearchListResult,
    SearchResultDto,
)
from modules.search.application.exceptions.search_application_errors import (
    InvalidSearchQueryError,
)
from modules.search.application.queries.search_queries import (
    SearchAiShowcaseQuery,
    SearchArchitectureQuery,
    SearchBlogQuery,
    SearchContentQuery,
    SearchProjectsQuery,
)
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.search_result import SearchResult
from modules.search.domain.value_objects.search_criteria import SearchCriteria


class SearchApplicationMapper:
    @staticmethod
    def to_search_list_result(
        page: PaginatedResult[SearchResult],
    ) -> SearchListResult:
        return SearchListResult(
            items=[
                SearchApplicationMapper.to_search_result_dto(item)
                for item in page.items
            ],
            page=page.page,
            page_size=page.page_size,
            total=page.total,
            pages=page.pages,
        )

    @staticmethod
    def to_search_result_dto(result: SearchResult) -> SearchResultDto:
        return SearchResultDto(
            id=result.id,
            content_type=result.content_type,
            title=result.title,
            slug=result.slug,
            excerpt_or_summary=result.excerpt_or_summary,
            rank=result.rank,
            is_featured=result.is_featured,
            published_at=result.published_at,
            cover_media_id=result.cover_media_id,
        )

    @staticmethod
    def to_criteria_from_content_query(
        query: SearchContentQuery,
    ) -> SearchCriteria:
        return SearchCriteria(
            query=query.query,
            page_request=_build_page_request(query.page, query.page_size),
            content_types=_normalize_content_types(query.content_types),
            featured_only=query.featured_only,
        )

    @staticmethod
    def to_criteria_from_projects_query(
        query: SearchProjectsQuery,
    ) -> SearchCriteria:
        return SearchCriteria(
            query=query.query,
            page_request=_build_page_request(query.page, query.page_size),
            content_types=frozenset({SearchContentType.PROJECT}),
            featured_only=query.featured_only,
        )

    @staticmethod
    def to_criteria_from_blog_query(query: SearchBlogQuery) -> SearchCriteria:
        return SearchCriteria(
            query=query.query,
            page_request=_build_page_request(query.page, query.page_size),
            content_types=frozenset({SearchContentType.BLOG}),
            featured_only=query.featured_only,
        )

    @staticmethod
    def to_criteria_from_architecture_query(
        query: SearchArchitectureQuery,
    ) -> SearchCriteria:
        return SearchCriteria(
            query=query.query,
            page_request=_build_page_request(query.page, query.page_size),
            content_types=frozenset({SearchContentType.ARCHITECTURE}),
            featured_only=query.featured_only,
        )

    @staticmethod
    def to_criteria_from_ai_showcase_query(
        query: SearchAiShowcaseQuery,
    ) -> SearchCriteria:
        return SearchCriteria(
            query=query.query,
            page_request=_build_page_request(query.page, query.page_size),
            content_types=frozenset({SearchContentType.AI_SHOWCASE}),
            featured_only=query.featured_only,
        )


def _build_page_request(page: int, page_size: int):
    from core.database.pagination import PageRequest

    try:
        return PageRequest(page=page, page_size=page_size)
    except ValueError as error:
        raise InvalidSearchQueryError(str(error)) from error


def _normalize_content_types(
    content_types: tuple[SearchContentType, ...] | None,
) -> frozenset[SearchContentType] | None:
    if content_types is None:
        return None
    if not content_types:
        raise InvalidSearchQueryError("content_types must not be empty when provided.")
    return frozenset(content_types)
