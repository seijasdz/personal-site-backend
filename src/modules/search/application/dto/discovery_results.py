from dataclasses import dataclass
from uuid import UUID

from modules.search.domain.enums.search_content_type import SearchContentType


@dataclass(frozen=True)
class RelatedContentItemResult:
    id: UUID
    content_type: SearchContentType
    title: str
    slug: str
    score: float
    cover_media_id: UUID | None


@dataclass(frozen=True)
class RelatedContentListResult:
    items: list[RelatedContentItemResult]
