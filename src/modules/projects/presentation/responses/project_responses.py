from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from shared.domain.enums.project_type import ProjectType
from shared.domain.enums.publication_status import PublicationStatus


class SeoMetaResponse(BaseModel):
    title: str
    description: str
    keywords: str
    og_image: str


class ProjectLinkResponse(BaseModel):
    label: str
    url: str
    type: str


class ProjectMetricResponse(BaseModel):
    label: str
    value: str


class ProjectTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class ProjectRelatedProjectResponse(BaseModel):
    related_project_id: UUID
    display_order: int


class ProjectResponse(BaseModel):
    project_id: UUID
    title: str
    slug: str
    summary: str
    description: str
    project_type: ProjectType
    publication_status: PublicationStatus
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMetaResponse
    cover_media_id: UUID | None
    links: list[ProjectLinkResponse]
    metrics: list[ProjectMetricResponse]
    technologies: list[ProjectTechnologyResponse]
    related_projects: list[ProjectRelatedProjectResponse]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


class ProjectListItemResponse(BaseModel):
    project_id: UUID
    title: str
    slug: str
    summary: str
    project_type: ProjectType
    publication_status: PublicationStatus
    is_featured: bool
    created_at: datetime
    updated_at: datetime


class ProjectListResponse(BaseModel):
    items: list[ProjectListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
