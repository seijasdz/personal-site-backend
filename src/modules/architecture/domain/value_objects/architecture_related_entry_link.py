from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ArchitectureRelatedEntryLink:
    related_entry_id: UUID
    display_order: int
