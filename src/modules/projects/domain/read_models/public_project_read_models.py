from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.project_type import ProjectType
from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class PublicProjectLinkReadModel:
    label: str
    url: str
    type: str


@dataclass(frozen=True)
class PublicProjectMetricReadModel:
    label: str
    value: str


@dataclass(frozen=True)
class PublicProjectTechnologyReadModel:
    technology_id: UUID
    display_order: int


@dataclass(frozen=True)
class PublicProjectDetailReadModel:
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
    links: list[PublicProjectLinkReadModel]
    metrics: list[PublicProjectMetricReadModel]
    technologies: list[PublicProjectTechnologyReadModel]
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicProjectListItemReadModel:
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
class PublicProjectListFilters:
    featured: bool | None = None
    project_type: ProjectType | None = None
