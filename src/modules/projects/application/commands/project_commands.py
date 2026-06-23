from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.project_link_type import ProjectLinkType
from shared.domain.enums.project_type import ProjectType
from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class ProjectLinkCommand:
    label: str
    url: str
    type: ProjectLinkType | str


@dataclass(frozen=True)
class ProjectMetricCommand:
    label: str
    value: str


@dataclass(frozen=True)
class ProjectSnapshotCommand:
    label: str
    value: str


@dataclass(frozen=True)
class ProjectGalleryMediaCommand:
    media_id: UUID
    display_order: int


@dataclass(frozen=True)
class ProjectTechnologyCommand:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class ProjectRelatedProjectCommand:
    related_project_id: UUID
    display_order: int


@dataclass(frozen=True)
class CreateProjectCommand:
    title: str
    summary: str
    description: str
    project_type: ProjectType
    actor_id: UUID
    slug: str | None = None
    publish_at: datetime | None = None
    seo_meta: SeoMeta | None = None
    cover_media_id: UUID | None = None
    links: list[ProjectLinkCommand] | None = None
    metrics: list[ProjectMetricCommand] | None = None
    gallery_media: list[ProjectGalleryMediaCommand] | None = None
    snapshot: list[ProjectSnapshotCommand] | None = None
    challenge: str | None = None
    solution: str | None = None
    outcome: str | None = None
    architecture_notes: str | None = None
    technologies: list[ProjectTechnologyCommand] | None = None
    related_projects: list[ProjectRelatedProjectCommand] | None = None


@dataclass(frozen=True)
class UpdateProjectCommand:
    project_id: UUID
    title: str
    summary: str
    description: str
    project_type: ProjectType
    is_featured: bool
    actor_id: UUID
    slug: str | None = None
    publish_at: datetime | None = None
    seo_meta: SeoMeta | None = None
    cover_media_id: UUID | None = None
    links: list[ProjectLinkCommand] | None = None
    metrics: list[ProjectMetricCommand] | None = None
    gallery_media: list[ProjectGalleryMediaCommand] | None = None
    snapshot: list[ProjectSnapshotCommand] | None = None
    challenge: str | None = None
    solution: str | None = None
    outcome: str | None = None
    architecture_notes: str | None = None
    technologies: list[ProjectTechnologyCommand] | None = None
    related_projects: list[ProjectRelatedProjectCommand] | None = None


@dataclass(frozen=True)
class DeleteProjectCommand:
    project_id: UUID
    actor_id: UUID


@dataclass(frozen=True)
class PublishProjectCommand:
    project_id: UUID
    actor_id: UUID


@dataclass(frozen=True)
class ArchiveProjectCommand:
    project_id: UUID
    actor_id: UUID
