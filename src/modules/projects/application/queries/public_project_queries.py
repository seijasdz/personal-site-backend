from dataclasses import dataclass

from shared.domain.enums.project_type import ProjectType


@dataclass(frozen=True)
class ListPublicProjectsQuery:
    page: int = 1
    page_size: int = 20
    featured: bool | None = None
    project_type: ProjectType | None = None


@dataclass(frozen=True)
class GetPublicProjectBySlugQuery:
    slug: str


@dataclass(frozen=True)
class GetPublicRelatedProjectsQuery:
    slug: str
    limit: int = 5
