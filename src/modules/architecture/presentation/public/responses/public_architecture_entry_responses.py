from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class SeoMetaResponse(BaseModel):
    title: str
    description: str
    keywords: str
    og_image: str


class PublicArchitectureTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class PublicArchitectureEntryResponse(BaseModel):
    id: UUID
    title: str
    slug: str
    summary: str
    content: str
    is_featured: bool
    seo_meta: SeoMetaResponse
    cover_media_id: UUID | None
    technologies: list[PublicArchitectureTechnologyResponse]
    created_at: datetime
    updated_at: datetime


class PublicArchitectureEntryListItemResponse(BaseModel):
    id: UUID
    title: str
    slug: str
    summary: str
    is_featured: bool
    cover_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


class PublicArchitectureEntryListResponse(BaseModel):
    items: list[PublicArchitectureEntryListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
