from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.project_type import ProjectType
from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class PublicProjectLinkResult:
    label: str
    url: str
    type: str


@dataclass(frozen=True)
class PublicProjectMetricResult:
    label: str
    value: str


@dataclass(frozen=True)
class PublicProjectSnapshotResult:
    label: str
    value: str


@dataclass(frozen=True)
class PublicProjectGalleryMediaResult:
    media_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicProjectTechnologyResult:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicProjectResult:
    id: UUID
    title: str
    slug: str
    summary: str
    description: str
    project_type: ProjectType
    is_featured: bool
    publish_at: datetime | None
    seo_meta: SeoMeta
    cover_media_id: UUID | None
    links: list[PublicProjectLinkResult]
    metrics: list[PublicProjectMetricResult]
    gallery_media: list[PublicProjectGalleryMediaResult]
    snapshot: list[PublicProjectSnapshotResult]
    challenge: str | None
    solution: str | None
    outcome: str | None
    architecture_notes: str | None
    technologies: list[PublicProjectTechnologyResult]
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicProjectListItemResult:
    id: UUID
    title: str
    slug: str
    summary: str
    project_type: ProjectType
    is_featured: bool
    cover_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicProjectListResult:
    items: list[PublicProjectListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
