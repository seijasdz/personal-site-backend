from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class AiShowcaseTechnologyResult:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class AiShowcaseRelatedEntryResult:
    related_entry_id: UUID
    display_order: int


@dataclass(frozen=True)
class AiShowcaseEntryResult:
    ai_showcase_entry_id: UUID
    title: str
    slug: str
    summary: str
    content: str
    publication_status: PublicationStatus
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMeta
    cover_media_id: UUID | None
    technologies: list[AiShowcaseTechnologyResult]
    related_entries: list[AiShowcaseRelatedEntryResult]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class AiShowcaseEntryListItemResult:
    ai_showcase_entry_id: UUID
    title: str
    slug: str
    summary: str
    publication_status: PublicationStatus
    is_featured: bool
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class AiShowcaseEntryListResult:
    items: list[AiShowcaseEntryListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
