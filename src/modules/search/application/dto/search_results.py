from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from modules.search.domain.enums.search_content_type import SearchContentType


@dataclass(frozen=True)
class SearchResultDto:
    id: UUID
    content_type: SearchContentType
    title: str
    slug: str
    excerpt_or_summary: str
    rank: float
    is_featured: bool
    published_at: datetime
    cover_media_id: UUID | None


@dataclass(frozen=True)
class SearchListResult:
    items: list[SearchResultDto]
    page: int
    page_size: int
    total: int
    pages: int
