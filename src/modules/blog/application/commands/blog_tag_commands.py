from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class CreateBlogTagCommand:
    name: str
    actor_id: UUID
    slug: str | None = None


@dataclass(frozen=True)
class UpdateBlogTagCommand:
    tag_id: UUID
    name: str
    actor_id: UUID
    slug: str | None = None


@dataclass(frozen=True)
class DeleteBlogTagCommand:
    tag_id: UUID
    actor_id: UUID
