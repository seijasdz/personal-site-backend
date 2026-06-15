from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ProjectRelatedProjectLink:
    related_project_id: UUID
    display_order: int
