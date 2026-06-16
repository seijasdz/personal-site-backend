from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class PublicBlogCategoryResult:
    id: UUID
    name: str
    slug: str


@dataclass(frozen=True)
class PublicBlogTagResult:
    id: UUID
    name: str
    slug: str


@dataclass(frozen=True)
class PublicBlogPostTechnologyResult:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicBlogPostResult:
    id: UUID
    title: str
    slug: str
    excerpt: str
    content: str
    reading_time: int
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMeta
    cover_media_id: UUID | None
    category: PublicBlogCategoryResult
    tags: list[PublicBlogTagResult]
    technologies: list[PublicBlogPostTechnologyResult]
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicBlogPostListItemResult:
    id: UUID
    title: str
    slug: str
    excerpt: str
    reading_time: int
    is_featured: bool
    cover_media_id: UUID | None
    category: PublicBlogCategoryResult
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicBlogPostListResult:
    items: list[PublicBlogPostListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
