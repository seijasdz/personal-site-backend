from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class ArchitectureTechnologyResult:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class ArchitectureRelatedEntryResult:
    related_entry_id: UUID
    display_order: int


@dataclass(frozen=True)
class ArchitectureEntryResult:
    architecture_entry_id: UUID
    title: str
    slug: str
    summary: str
    content: str
    publication_status: PublicationStatus
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMeta
    cover_media_id: UUID | None
    technologies: list[ArchitectureTechnologyResult]
    related_entries: list[ArchitectureRelatedEntryResult]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ArchitectureEntryListItemResult:
    architecture_entry_id: UUID
    title: str
    slug: str
    summary: str
    publication_status: PublicationStatus
    is_featured: bool
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ArchitectureEntryListResult:
    items: list[ArchitectureEntryListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
