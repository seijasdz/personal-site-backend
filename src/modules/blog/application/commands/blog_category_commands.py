from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class CreateBlogCategoryCommand:
    name: str
    actor_id: UUID
    slug: str | None = None
    description: str | None = None


@dataclass(frozen=True)
class UpdateBlogCategoryCommand:
    category_id: UUID
    name: str
    actor_id: UUID
    slug: str | None = None
    description: str | None = None


@dataclass(frozen=True)
class DeleteBlogCategoryCommand:
    category_id: UUID
    actor_id: UUID
