from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from shared.domain.enums.publication_status import PublicationStatus


class SeoMetaResponse(BaseModel):
    title: str
    description: str
    keywords: str
    og_image: str


class AiShowcaseTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class AiShowcaseRelatedEntryResponse(BaseModel):
    related_entry_id: UUID
    display_order: int


class AiShowcaseEntryResponse(BaseModel):
    ai_showcase_entry_id: UUID
    title: str
    slug: str
    summary: str
    content: str
    publication_status: PublicationStatus
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMetaResponse
    cover_media_id: UUID | None
    technologies: list[AiShowcaseTechnologyResponse]
    related_entries: list[AiShowcaseRelatedEntryResponse]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


class AiShowcaseEntryListItemResponse(BaseModel):
    ai_showcase_entry_id: UUID
    title: str
    slug: str
    summary: str
    publication_status: PublicationStatus
    is_featured: bool
    created_at: datetime
    updated_at: datetime


class AiShowcaseEntryListResponse(BaseModel):
    items: list[AiShowcaseEntryListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
