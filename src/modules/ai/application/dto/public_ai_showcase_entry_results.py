from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class PublicAiShowcaseTechnologyResult:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicAiShowcaseEntryResult:
    id: UUID
    title: str
    slug: str
    summary: str
    content: str
    is_featured: bool
    seo_meta: SeoMeta
    cover_media_id: UUID | None
    technologies: list[PublicAiShowcaseTechnologyResult]
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicAiShowcaseEntryListItemResult:
    id: UUID
    title: str
    slug: str
    summary: str
    is_featured: bool
    cover_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicAiShowcaseEntryListResult:
    items: list[PublicAiShowcaseEntryListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
