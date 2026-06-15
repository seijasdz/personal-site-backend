from dataclasses import dataclass
from uuid import UUID

from core.events.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class ProjectPublishedEvent(DomainEvent):
    project_id: UUID
    slug: str


@dataclass(frozen=True, kw_only=True)
class ProjectArchivedEvent(DomainEvent):
    project_id: UUID
    slug: str


@dataclass(frozen=True, kw_only=True)
class ProjectFeaturedEvent(DomainEvent):
    project_id: UUID
    slug: str
