from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from shared.domain.enums.publication_status import PublicationStatus


class SeoMetaResponse(BaseModel):
    title: str
    description: str
    keywords: str
    og_image: str


class BlogPostTagResponse(BaseModel):
    tag_id: UUID


class BlogPostTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class BlogPostRelatedPostResponse(BaseModel):
    related_post_id: UUID
    display_order: int


class BlogPostResponse(BaseModel):
    blog_post_id: UUID
    title: str
    slug: str
    excerpt: str
    content: str
    reading_time: int
    publication_status: PublicationStatus
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMetaResponse
    cover_media_id: UUID | None
    category_id: UUID
    tags: list[BlogPostTagResponse]
    technologies: list[BlogPostTechnologyResponse]
    related_posts: list[BlogPostRelatedPostResponse]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


class BlogPostListItemResponse(BaseModel):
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


class BlogPostListResponse(BaseModel):
    items: list[BlogPostListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
