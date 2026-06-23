from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from modules.projects.presentation.schema_examples.project_schema_examples import (
    CREATE_PROJECT_REQUEST_EXAMPLE,
)
from shared.domain.enums.project_link_type import ProjectLinkType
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
    type: ProjectLinkType


class ProjectMetricRequest(BaseModel):
    label: str = Field(
        min_length=1,
        description="Quantitative metric label (e.g. Monthly Users, Latency).",
    )
    value: str = Field(
        min_length=1,
        description="Quantitative metric value (e.g. 2500+, 80ms).",
    )


class ProjectSnapshotRequest(BaseModel):
    label: str = Field(
        min_length=1,
        description="Descriptive metadata label (e.g. Role, Duration, Team Size).",
    )
    value: str = Field(
        min_length=1,
        description="Descriptive metadata value (e.g. Lead Engineer, 4 Months).",
    )


class ProjectGalleryMediaRequest(BaseModel):
    media_id: UUID
    display_order: int = Field(ge=0)


class ProjectTechnologyRequest(BaseModel):
    technology_id: UUID
    display_order: int = Field(ge=0)


class ProjectRelatedProjectRequest(BaseModel):
    related_project_id: UUID
    display_order: int = Field(ge=0)


class CreateProjectRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"examples": [CREATE_PROJECT_REQUEST_EXAMPLE]})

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
    gallery_media: list[ProjectGalleryMediaRequest] = Field(default_factory=list)
    snapshot: list[ProjectSnapshotRequest] = Field(default_factory=list)
    challenge: str | None = None
    solution: str | None = None
    outcome: str | None = None
    architecture_notes: str | None = None
    technologies: list[ProjectTechnologyRequest] = Field(default_factory=list)
    related_projects: list[ProjectRelatedProjectRequest] = Field(default_factory=list)

    @field_validator("cover_media_id", mode="before")
    @classmethod
    def normalize_cover_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)


class UpdateProjectRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"examples": [CREATE_PROJECT_REQUEST_EXAMPLE]})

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
    gallery_media: list[ProjectGalleryMediaRequest] = Field(default_factory=list)
    snapshot: list[ProjectSnapshotRequest] = Field(default_factory=list)
    challenge: str | None = None
    solution: str | None = None
    outcome: str | None = None
    architecture_notes: str | None = None
    technologies: list[ProjectTechnologyRequest] = Field(default_factory=list)
    related_projects: list[ProjectRelatedProjectRequest] = Field(default_factory=list)

    @field_validator("cover_media_id", mode="before")
    @classmethod
    def normalize_cover_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)
