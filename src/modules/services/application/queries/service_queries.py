from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetServiceQuery:
    service_id: UUID


@dataclass(frozen=True)
class GetServiceBySlugQuery:
    slug: str


@dataclass(frozen=True)
class ListServicesQuery:
    page: int = 1
    page_size: int = 20
