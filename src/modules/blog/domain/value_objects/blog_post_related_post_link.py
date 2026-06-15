from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class BlogPostRelatedPostLink:
    related_post_id: UUID
    display_order: int
