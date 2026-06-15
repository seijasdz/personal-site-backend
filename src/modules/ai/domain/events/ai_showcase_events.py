from dataclasses import dataclass
from uuid import UUID

from core.events.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class AiShowcaseEntryPublishedEvent(DomainEvent):
    ai_showcase_entry_id: UUID
    slug: str


@dataclass(frozen=True, kw_only=True)
class AiShowcaseEntryArchivedEvent(DomainEvent):
    ai_showcase_entry_id: UUID
    slug: str
