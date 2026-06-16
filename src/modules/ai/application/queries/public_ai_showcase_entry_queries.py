from dataclasses import dataclass


@dataclass(frozen=True)
class ListPublicAiShowcaseEntriesQuery:
    page: int = 1
    page_size: int = 20
    featured: bool | None = None


@dataclass(frozen=True)
class GetPublicAiShowcaseEntryBySlugQuery:
    slug: str


@dataclass(frozen=True)
class GetPublicRelatedAiShowcaseEntriesQuery:
    slug: str
    limit: int = 5
