from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetArchitectureEntryQuery:
    architecture_entry_id: UUID


@dataclass(frozen=True)
class GetArchitectureEntryBySlugQuery:
    slug: str


@dataclass(frozen=True)
class ListArchitectureEntriesQuery:
    page: int
    page_size: int
