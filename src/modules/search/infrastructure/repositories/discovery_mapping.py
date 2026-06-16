from modules.search.domain.constants import MANUAL_RELATIONSHIP_BASE_SCORE
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.discovery_candidate import DiscoveryCandidate
from modules.search.domain.read_models.related_content_result import (
    RelatedContentResult,
)


def manual_related_result(
    *,
    content_type: SearchContentType,
    item_id,
    title: str,
    slug: str,
    cover_media_id,
    display_order: int,
) -> RelatedContentResult:
    return RelatedContentResult(
        id=item_id,
        content_type=content_type,
        title=title,
        slug=slug,
        score=MANUAL_RELATIONSHIP_BASE_SCORE - display_order,
        cover_media_id=cover_media_id,
    )


def map_candidate_row(
    row,
    *,
    content_type: SearchContentType,
) -> DiscoveryCandidate:
    return DiscoveryCandidate(
        id=row.id,
        content_type=content_type,
        title=row.title,
        slug=row.slug,
        cover_media_id=row.cover_media_id,
        shared_technology_count=int(row.shared_technology_count),
        is_featured=row.is_featured,
        updated_at=row.updated_at,
    )
