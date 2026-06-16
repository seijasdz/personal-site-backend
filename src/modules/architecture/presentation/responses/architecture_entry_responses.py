from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from shared.domain.enums.publication_status import PublicationStatus


class SeoMetaResponse(BaseModel):
    title: str
    description: str
    keywords: str
    og_image: str


class ArchitectureTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class ArchitectureRelatedEntryResponse(BaseModel):
    related_entry_id: UUID
    display_order: int


class ArchitectureEntryResponse(BaseModel):
    architecture_entry_id: UUID
    title: str
    slug: str
    summary: str
    content: str
    publication_status: PublicationStatus
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMetaResponse
    cover_media_id: UUID | None
    technologies: list[ArchitectureTechnologyResponse]
    related_entries: list[ArchitectureRelatedEntryResponse]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


class ArchitectureEntryListItemResponse(BaseModel):
    architecture_entry_id: UUID
    title: str
    slug: str
    summary: str
    publication_status: PublicationStatus
    is_featured: bool
    created_at: datetime
    updated_at: datetime


class ArchitectureEntryListResponse(BaseModel):
    items: list[ArchitectureEntryListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
