from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class PublishMediaCommand:
    media_id: UUID


@dataclass(frozen=True)
class ArchiveMediaCommand:
    media_id: UUID
