from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from modules.search.domain.enums.search_content_type import SearchContentType


class PublicSearchResultResponse(BaseModel):
    id: UUID
    content_type: SearchContentType
    title: str
    slug: str
    excerpt_or_summary: str
    rank: float
    is_featured: bool
    published_at: datetime
    cover_media_id: UUID | None


class PublicSearchListResponse(BaseModel):
    items: list[PublicSearchResultResponse]
    page: int
    page_size: int
    total: int
    pages: int
