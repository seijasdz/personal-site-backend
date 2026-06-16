from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class SeoMetaResponse(BaseModel):
    title: str
    description: str
    keywords: str
    og_image: str


class PublicAiShowcaseTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class PublicAiShowcaseEntryResponse(BaseModel):
    id: UUID
    title: str
    slug: str
    summary: str
    content: str
    is_featured: bool
    seo_meta: SeoMetaResponse
    cover_media_id: UUID | None
    technologies: list[PublicAiShowcaseTechnologyResponse]
    created_at: datetime
    updated_at: datetime


class PublicAiShowcaseEntryListItemResponse(BaseModel):
    id: UUID
    title: str
    slug: str
    summary: str
    is_featured: bool
    cover_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


class PublicAiShowcaseEntryListResponse(BaseModel):
    items: list[PublicAiShowcaseEntryListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
