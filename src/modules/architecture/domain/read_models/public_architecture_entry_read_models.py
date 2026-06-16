from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class PublicArchitectureTechnologyReadModel:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicArchitectureEntryDetailReadModel:
    id: UUID
    title: str
    slug: str
    summary: str
    content: str
    is_featured: bool
    seo_meta: SeoMeta
    cover_media_id: UUID | None
    technologies: list[PublicArchitectureTechnologyReadModel]
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicArchitectureEntryListItemReadModel:
    id: UUID
    title: str
    slug: str
    summary: str
    is_featured: bool
    cover_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicArchitectureEntryListFilters:
    featured: bool | None = None
