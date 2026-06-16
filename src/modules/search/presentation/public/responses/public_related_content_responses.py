from uuid import UUID

from pydantic import BaseModel

from modules.search.domain.enums.search_content_type import SearchContentType


class PublicRelatedContentResponse(BaseModel):
    id: UUID
    content_type: SearchContentType
    title: str
    slug: str
    score: float
    cover_media_id: UUID | None


class PublicRelatedContentListResponse(BaseModel):
    items: list[PublicRelatedContentResponse]
