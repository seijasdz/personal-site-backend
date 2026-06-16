from modules.search.application.dto.discovery_results import (
    RelatedContentItemResult,
    RelatedContentListResult,
)
from modules.search.application.exceptions.search_application_errors import (
    InvalidSearchQueryError,
)
from modules.search.application.queries.discovery_queries import (
    GetRelatedAiShowcaseEntriesQuery,
    GetRelatedArchitectureEntriesQuery,
    GetRelatedBlogPostsQuery,
    GetRelatedProjectsQuery,
)
from modules.search.domain.constants import (
    DEFAULT_RELATED_CONTENT_LIMIT,
    MAX_RELATED_CONTENT_LIMIT,
)
from modules.search.domain.read_models.related_content_result import (
    RelatedContentResult,
)


class DiscoveryApplicationMapper:
    @staticmethod
    def to_related_content_list_result(
        items: list[RelatedContentResult],
    ) -> RelatedContentListResult:
        return RelatedContentListResult(
            items=[
                DiscoveryApplicationMapper.to_related_content_item_result(item)
                for item in items
            ]
        )

    @staticmethod
    def to_related_content_item_result(
        item: RelatedContentResult,
    ) -> RelatedContentItemResult:
        return RelatedContentItemResult(
            id=item.id,
            content_type=item.content_type,
            title=item.title,
            slug=item.slug,
            score=item.score,
            cover_media_id=item.cover_media_id,
        )

    @staticmethod
    def normalize_limit(limit: int) -> int:
        if limit < 1:
            raise InvalidSearchQueryError("limit must be greater than or equal to 1.")
        if limit > MAX_RELATED_CONTENT_LIMIT:
            raise InvalidSearchQueryError(
                f"limit must not exceed {MAX_RELATED_CONTENT_LIMIT}."
            )
        return limit

    @staticmethod
    def resolve_limit(limit: int | None) -> int:
        if limit is None:
            return DEFAULT_RELATED_CONTENT_LIMIT
        return DiscoveryApplicationMapper.normalize_limit(limit)


def validate_projects_query(query: GetRelatedProjectsQuery) -> int:
    return DiscoveryApplicationMapper.normalize_limit(query.limit)


def validate_blog_query(query: GetRelatedBlogPostsQuery) -> int:
    return DiscoveryApplicationMapper.normalize_limit(query.limit)


def validate_architecture_query(query: GetRelatedArchitectureEntriesQuery) -> int:
    return DiscoveryApplicationMapper.normalize_limit(query.limit)


def validate_ai_showcase_query(query: GetRelatedAiShowcaseEntriesQuery) -> int:
    return DiscoveryApplicationMapper.normalize_limit(query.limit)
