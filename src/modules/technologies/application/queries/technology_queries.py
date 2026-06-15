from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetTechnologyQuery:
    technology_id: UUID


@dataclass(frozen=True)
class GetTechnologyBySlugQuery:
    slug: str


@dataclass(frozen=True)
class ListTechnologiesQuery:
    page: int = 1
    page_size: int = 20
