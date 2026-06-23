from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.project_type import ProjectType
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class ProjectLinkResult:
    label: str
    url: str
    type: str


@dataclass(frozen=True)
class ProjectMetricResult:
    label: str
    value: str


@dataclass(frozen=True)
class ProjectSnapshotResult:
    label: str
    value: str


@dataclass(frozen=True)
class ProjectGalleryMediaResult:
    media_id: UUID
    display_order: int


@dataclass(frozen=True)
class ProjectTechnologyResult:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class ProjectRelatedProjectResult:
    related_project_id: UUID
    display_order: int


@dataclass(frozen=True)
class ProjectResult:
    project_id: UUID
    title: str
    slug: str
    summary: str
    description: str
    project_type: ProjectType
    publication_status: PublicationStatus
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMeta
    cover_media_id: UUID | None
    links: list[ProjectLinkResult]
    metrics: list[ProjectMetricResult]
    gallery_media: list[ProjectGalleryMediaResult]
    snapshot: list[ProjectSnapshotResult]
    challenge: str | None
    solution: str | None
    outcome: str | None
    architecture_notes: str | None
    technologies: list[ProjectTechnologyResult]
    related_projects: list[ProjectRelatedProjectResult]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ProjectListItemResult:
    project_id: UUID
    title: str
    slug: str
    summary: str
    project_type: ProjectType
    publication_status: PublicationStatus
    is_featured: bool
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ProjectListResult:
    items: list[ProjectListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
