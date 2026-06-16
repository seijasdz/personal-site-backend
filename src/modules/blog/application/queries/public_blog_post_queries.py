from dataclasses import dataclass


@dataclass(frozen=True)
class ListPublicBlogPostsQuery:
    page: int = 1
    page_size: int = 20
    featured: bool | None = None
    category: str | None = None
    tag: str | None = None


@dataclass(frozen=True)
class GetPublicBlogPostBySlugQuery:
    slug: str


@dataclass(frozen=True)
class GetPublicRelatedBlogPostsQuery:
    slug: str
    limit: int = 5
