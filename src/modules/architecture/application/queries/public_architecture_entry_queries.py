from dataclasses import dataclass


@dataclass(frozen=True)
class ListPublicArchitectureEntriesQuery:
    page: int = 1
    page_size: int = 20
    featured: bool | None = None


@dataclass(frozen=True)
class GetPublicArchitectureEntryBySlugQuery:
    slug: str


@dataclass(frozen=True)
class GetPublicRelatedArchitectureEntriesQuery:
    slug: str
    limit: int = 5
