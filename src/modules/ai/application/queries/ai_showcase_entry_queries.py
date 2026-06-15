from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetAiShowcaseEntryQuery:
    ai_showcase_entry_id: UUID


@dataclass(frozen=True)
class GetAiShowcaseEntryBySlugQuery:
    slug: str


@dataclass(frozen=True)
class ListAiShowcaseEntriesQuery:
    page: int
    page_size: int
