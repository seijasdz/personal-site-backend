from dataclasses import dataclass
from uuid import UUID

from core.events.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class BlogPostPublishedEvent(DomainEvent):
    blog_post_id: UUID
    slug: str


@dataclass(frozen=True, kw_only=True)
class BlogPostArchivedEvent(DomainEvent):
    blog_post_id: UUID
    slug: str
