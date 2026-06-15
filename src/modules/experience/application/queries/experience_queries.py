from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetExperienceEntryQuery:
    experience_id: UUID


@dataclass(frozen=True)
class ListExperienceEntriesQuery:
    page: int = 1
    page_size: int = 20
