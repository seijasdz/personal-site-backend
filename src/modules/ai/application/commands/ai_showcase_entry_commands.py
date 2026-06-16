from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class AiShowcaseTechnologyCommand:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class AiShowcaseRelatedEntryCommand:
    related_entry_id: UUID
    display_order: int


@dataclass(frozen=True)
class CreateAiShowcaseEntryCommand:
    title: str
    summary: str
    content: str
    actor_id: UUID
    slug: str | None = None
    seo_meta: SeoMeta | None = None
    publish_at: datetime | None = None
    cover_media_id: UUID | None = None
    technologies: list[AiShowcaseTechnologyCommand] | None = None
    related_entries: list[AiShowcaseRelatedEntryCommand] | None = None


@dataclass(frozen=True)
class UpdateAiShowcaseEntryCommand:
    ai_showcase_entry_id: UUID
    title: str
    summary: str
    content: str
    is_featured: bool
    actor_id: UUID
    slug: str | None = None
    seo_meta: SeoMeta | None = None
    publish_at: datetime | None = None
    cover_media_id: UUID | None = None
    technologies: list[AiShowcaseTechnologyCommand] | None = None
    related_entries: list[AiShowcaseRelatedEntryCommand] | None = None


@dataclass(frozen=True)
class DeleteAiShowcaseEntryCommand:
    ai_showcase_entry_id: UUID
    actor_id: UUID


@dataclass(frozen=True)
class PublishAiShowcaseEntryCommand:
    ai_showcase_entry_id: UUID
    actor_id: UUID


@dataclass(frozen=True)
class ArchiveAiShowcaseEntryCommand:
    ai_showcase_entry_id: UUID
    actor_id: UUID
