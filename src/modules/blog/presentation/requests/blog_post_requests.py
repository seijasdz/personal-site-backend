from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from shared.presentation.uuid_form import normalize_optional_uuid


class SeoMetaRequest(BaseModel):
    title: str = ""
    description: str = ""
    keywords: str = ""
    og_image: str = ""


class BlogPostTagRequest(BaseModel):
    tag_id: UUID


class BlogPostTechnologyRequest(BaseModel):
    technology_id: UUID
    display_order: int = Field(ge=0)


class BlogPostRelatedPostRequest(BaseModel):
    related_post_id: UUID
    display_order: int = Field(ge=0)


class CreateBlogPostRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    excerpt: str = Field(min_length=1)
    content: str = Field(min_length=1)
    category_id: UUID
    slug: str | None = Field(default=None, max_length=255)
    publish_at: datetime | None = None
    seo_meta: SeoMetaRequest | None = None
    cover_media_id: UUID | None = None
    tags: list[BlogPostTagRequest] = Field(default_factory=list)
    technologies: list[BlogPostTechnologyRequest] = Field(default_factory=list)
    related_posts: list[BlogPostRelatedPostRequest] = Field(default_factory=list)

    @field_validator("cover_media_id", mode="before")
    @classmethod
    def normalize_cover_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)


class UpdateBlogPostRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    excerpt: str = Field(min_length=1)
    content: str = Field(min_length=1)
    category_id: UUID
    is_featured: bool
    slug: str | None = Field(default=None, max_length=255)
    publish_at: datetime | None = None
    seo_meta: SeoMetaRequest | None = None
    cover_media_id: UUID | None = None
    tags: list[BlogPostTagRequest] = Field(default_factory=list)
    technologies: list[BlogPostTechnologyRequest] = Field(default_factory=list)
    related_posts: list[BlogPostRelatedPostRequest] = Field(default_factory=list)

    @field_validator("cover_media_id", mode="before")
    @classmethod
    def normalize_cover_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)
