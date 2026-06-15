from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetBlogPostQuery:
    blog_post_id: UUID


@dataclass(frozen=True)
class GetBlogPostBySlugQuery:
    slug: str


@dataclass(frozen=True)
class ListBlogPostsQuery:
    page: int = 1
    page_size: int = 20
