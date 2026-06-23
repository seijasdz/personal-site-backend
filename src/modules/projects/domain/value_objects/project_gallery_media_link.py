from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ProjectGalleryMediaLink:
    media_id: UUID
    display_order: int
