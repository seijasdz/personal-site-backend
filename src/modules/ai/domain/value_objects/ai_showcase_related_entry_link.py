from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class AiShowcaseRelatedEntryLink:
    related_entry_id: UUID
    display_order: int
