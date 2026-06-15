from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class BlogPostTagCommand:
    tag_id: UUID


@dataclass(frozen=True)
class BlogPostTechnologyCommand:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class BlogPostRelatedPostCommand:
    related_post_id: UUID
    display_order: int


@dataclass(frozen=True)
class CreateBlogPostCommand:
    title: str
    excerpt: str
    content: str
    category_id: UUID
    actor_id: UUID
    slug: str | None = None
    publish_at: datetime | None = None
    seo_meta: SeoMeta | None = None
    cover_media_id: UUID | None = None
    tags: list[BlogPostTagCommand] | None = None
    technologies: list[BlogPostTechnologyCommand] | None = None
    related_posts: list[BlogPostRelatedPostCommand] | None = None


@dataclass(frozen=True)
class UpdateBlogPostCommand:
    blog_post_id: UUID
    title: str
    excerpt: str
    content: str
    category_id: UUID
    is_featured: bool
    actor_id: UUID
    slug: str | None = None
    publish_at: datetime | None = None
    seo_meta: SeoMeta | None = None
    cover_media_id: UUID | None = None
    tags: list[BlogPostTagCommand] | None = None
    technologies: list[BlogPostTechnologyCommand] | None = None
    related_posts: list[BlogPostRelatedPostCommand] | None = None


@dataclass(frozen=True)
class DeleteBlogPostCommand:
    blog_post_id: UUID
    actor_id: UUID


@dataclass(frozen=True)
class PublishBlogPostCommand:
    blog_post_id: UUID
    actor_id: UUID


@dataclass(frozen=True)
class ArchiveBlogPostCommand:
    blog_post_id: UUID
    actor_id: UUID
