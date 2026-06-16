from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from shared.domain.enums.project_type import ProjectType


class SeoMetaResponse(BaseModel):
    title: str
    description: str
    keywords: str
    og_image: str


class PublicProjectLinkResponse(BaseModel):
    label: str
    url: str
    type: str


class PublicProjectMetricResponse(BaseModel):
    label: str
    value: str


class PublicProjectTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class PublicProjectResponse(BaseModel):
    id: UUID
    title: str
    slug: str
    summary: str
    description: str
    project_type: ProjectType
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMetaResponse
    cover_media_id: UUID | None
    links: list[PublicProjectLinkResponse]
    metrics: list[PublicProjectMetricResponse]
    technologies: list[PublicProjectTechnologyResponse]
    created_at: datetime
    updated_at: datetime


class PublicProjectListItemResponse(BaseModel):
    id: UUID
    title: str
    slug: str
    summary: str
    project_type: ProjectType
    is_featured: bool
    cover_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


class PublicProjectListResponse(BaseModel):
    items: list[PublicProjectListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
