from dataclasses import dataclass


@dataclass(frozen=True)
class ListPublicTechnologiesQuery:
    page: int
    page_size: int


@dataclass(frozen=True)
class GetPublicTechnologyBySlugQuery:
    slug: str
