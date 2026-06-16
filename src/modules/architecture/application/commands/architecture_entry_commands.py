from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class ArchitectureTechnologyCommand:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class ArchitectureRelatedEntryCommand:
    related_entry_id: UUID
    display_order: int


@dataclass(frozen=True)
class CreateArchitectureEntryCommand:
    title: str
    summary: str
    content: str
    actor_id: UUID
    slug: str | None = None
    seo_meta: SeoMeta | None = None
    publish_at: datetime | None = None
    cover_media_id: UUID | None = None
    technologies: list[ArchitectureTechnologyCommand] | None = None
    related_entries: list[ArchitectureRelatedEntryCommand] | None = None


@dataclass(frozen=True)
class UpdateArchitectureEntryCommand:
    architecture_entry_id: UUID
    title: str
    summary: str
    content: str
    is_featured: bool
    actor_id: UUID
    slug: str | None = None
    seo_meta: SeoMeta | None = None
    publish_at: datetime | None = None
    cover_media_id: UUID | None = None
    technologies: list[ArchitectureTechnologyCommand] | None = None
    related_entries: list[ArchitectureRelatedEntryCommand] | None = None


@dataclass(frozen=True)
class DeleteArchitectureEntryCommand:
    architecture_entry_id: UUID
    actor_id: UUID


@dataclass(frozen=True)
class PublishArchitectureEntryCommand:
    architecture_entry_id: UUID
    actor_id: UUID


@dataclass(frozen=True)
class ArchiveArchitectureEntryCommand:
    architecture_entry_id: UUID
    actor_id: UUID
