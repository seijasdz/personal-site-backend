from dataclasses import dataclass
from uuid import UUID

from core.events.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class ArchitectureEntryPublishedEvent(DomainEvent):
    architecture_entry_id: UUID
    slug: str


@dataclass(frozen=True, kw_only=True)
class ArchitectureEntryArchivedEvent(DomainEvent):
    architecture_entry_id: UUID
    slug: str
