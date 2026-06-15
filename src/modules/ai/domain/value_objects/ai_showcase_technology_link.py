from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class AiShowcaseTechnologyLink:
    technology_id: UUID
    display_order: int
