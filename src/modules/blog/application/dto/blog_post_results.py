from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class BlogPostTagResult:
    tag_id: UUID


@dataclass(frozen=True)
class BlogPostTechnologyResult:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class BlogPostRelatedPostResult:
    related_post_id: UUID
    display_order: int


@dataclass(frozen=True)
class BlogPostResult:
    blog_post_id: UUID
    title: str
    slug: str
    excerpt: str
    content: str
    reading_time: int
    publication_status: PublicationStatus
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMeta
    cover_media_id: UUID | None
    category_id: UUID
    tags: list[BlogPostTagResult]
    technologies: list[BlogPostTechnologyResult]
    related_posts: list[BlogPostRelatedPostResult]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class BlogPostListItemResult:
    blog_post_id: UUID
    title: str
    slug: str
    excerpt: str
    reading_time: int
    publication_status: PublicationStatus
    is_featured: bool
    category_id: UUID
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class BlogPostListResult:
    items: list[BlogPostListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
