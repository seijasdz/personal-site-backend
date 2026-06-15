from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetCertificationQuery:
    certification_id: UUID


@dataclass(frozen=True)
class GetCertificationBySlugQuery:
    slug: str


@dataclass(frozen=True)
class ListCertificationsQuery:
    page: int = 1
    page_size: int = 20
