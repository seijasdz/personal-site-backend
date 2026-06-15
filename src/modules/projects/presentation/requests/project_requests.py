from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from shared.domain.enums.project_type import ProjectType
from shared.presentation.uuid_form import normalize_optional_uuid


class SeoMetaRequest(BaseModel):
    title: str = ""
    description: str = ""
    keywords: str = ""
    og_image: str = ""


class ProjectLinkRequest(BaseModel):
    label: str = Field(min_length=1)
    url: str = Field(min_length=1)
    type: str = Field(min_length=1)


class ProjectMetricRequest(BaseModel):
    label: str = Field(min_length=1)
    value: str = Field(min_length=1)


class ProjectTechnologyRequest(BaseModel):
    technology_id: UUID
    display_order: int = Field(ge=0)


class ProjectRelatedProjectRequest(BaseModel):
    related_project_id: UUID
    display_order: int = Field(ge=0)


class CreateProjectRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    summary: str = Field(min_length=1)
    description: str = Field(min_length=1)
    project_type: ProjectType
    slug: str | None = Field(default=None, max_length=255)
    publish_at: datetime | None = None
    seo_meta: SeoMetaRequest | None = None
    cover_media_id: UUID | None = None
    links: list[ProjectLinkRequest] = Field(default_factory=list)
    metrics: list[ProjectMetricRequest] = Field(default_factory=list)
    technologies: list[ProjectTechnologyRequest] = Field(default_factory=list)
    related_projects: list[ProjectRelatedProjectRequest] = Field(default_factory=list)

    @field_validator("cover_media_id", mode="before")
    @classmethod
    def normalize_cover_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)


class UpdateProjectRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    summary: str = Field(min_length=1)
    description: str = Field(min_length=1)
    project_type: ProjectType
    is_featured: bool
    slug: str | None = Field(default=None, max_length=255)
    publish_at: datetime | None = None
    seo_meta: SeoMetaRequest | None = None
    cover_media_id: UUID | None = None
    links: list[ProjectLinkRequest] = Field(default_factory=list)
    metrics: list[ProjectMetricRequest] = Field(default_factory=list)
    technologies: list[ProjectTechnologyRequest] = Field(default_factory=list)
    related_projects: list[ProjectRelatedProjectRequest] = Field(default_factory=list)

    @field_validator("cover_media_id", mode="before")
    @classmethod
    def normalize_cover_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)
