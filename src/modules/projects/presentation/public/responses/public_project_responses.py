from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from modules.projects.presentation.schema_examples.project_schema_examples import (
    PUBLIC_PROJECT_RESPONSE_EXAMPLE,
)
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


class PublicProjectSnapshotResponse(BaseModel):
    label: str
    value: str


class PublicProjectGalleryMediaResponse(BaseModel):
    media_id: UUID
    display_order: int


class PublicProjectTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class PublicProjectResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={"examples": [PUBLIC_PROJECT_RESPONSE_EXAMPLE]}
    )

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
    gallery_media: list[PublicProjectGalleryMediaResponse]
    snapshot: list[PublicProjectSnapshotResponse]
    challenge: str | None
    solution: str | None
    outcome: str | None
    architecture_notes: str | None = Field(
        default=None,
        description="Optional engineering deep dive. Render only when populated.",
    )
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
