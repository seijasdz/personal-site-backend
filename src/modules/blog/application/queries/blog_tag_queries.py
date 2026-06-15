from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetBlogTagQuery:
    tag_id: UUID


@dataclass(frozen=True)
class ListBlogTagsQuery:
    page: int = 1
    page_size: int = 20
