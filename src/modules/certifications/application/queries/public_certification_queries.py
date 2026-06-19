from dataclasses import dataclass


@dataclass(frozen=True)
class ListPublicCertificationsQuery:
    page: int
    page_size: int
    featured: bool | None = None
