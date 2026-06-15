from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetProjectQuery:
    project_id: UUID


@dataclass(frozen=True)
class GetProjectBySlugQuery:
    slug: str


@dataclass(frozen=True)
class ListProjectsQuery:
    page: int
    page_size: int
