from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class PublicBlogCategoryResponse(BaseModel):
    id: UUID
    name: str
    slug: str


class PublicBlogTagResponse(BaseModel):
    id: UUID
    name: str
    slug: str


class PublicBlogPostTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class SeoMetaResponse(BaseModel):
    title: str
    description: str
    keywords: str
    og_image: str


class PublicBlogPostResponse(BaseModel):
    id: UUID
    title: str
    slug: str
    excerpt: str
    content: str
    reading_time: int
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMetaResponse
    cover_media_id: UUID | None
    category: PublicBlogCategoryResponse
    tags: list[PublicBlogTagResponse]
    technologies: list[PublicBlogPostTechnologyResponse]
    created_at: datetime
    updated_at: datetime


class PublicBlogPostListItemResponse(BaseModel):
    id: UUID
    title: str
    slug: str
    excerpt: str
    reading_time: int
    is_featured: bool
    cover_media_id: UUID | None
    category: PublicBlogCategoryResponse
    created_at: datetime
    updated_at: datetime


class PublicBlogPostListResponse(BaseModel):
    items: list[PublicBlogPostListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
