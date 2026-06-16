from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class PublicBlogCategoryReadModel:
    id: UUID
    name: str
    slug: str


@dataclass(frozen=True)
class PublicBlogTagReadModel:
    id: UUID
    name: str
    slug: str


@dataclass(frozen=True)
class PublicBlogPostTechnologyReadModel:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicBlogPostDetailReadModel:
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
    category: PublicBlogCategoryReadModel
    tags: list[PublicBlogTagReadModel]
    technologies: list[PublicBlogPostTechnologyReadModel]
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicBlogPostListItemReadModel:
    id: UUID
    title: str
    slug: str
    excerpt: str
    reading_time: int
    is_featured: bool
    cover_media_id: UUID | None
    category: PublicBlogCategoryReadModel
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicBlogPostListFilters:
    featured: bool | None = None
    category_slug: str | None = None
    tag_slug: str | None = None
