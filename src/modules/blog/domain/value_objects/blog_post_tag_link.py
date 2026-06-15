from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class BlogPostTagLink:
    tag_id: UUID
