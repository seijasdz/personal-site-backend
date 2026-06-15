from dataclasses import dataclass
from uuid import UUID

from core.events.domain_event import DomainEvent


@dataclass(frozen=True, kw_only=True)
class MediaUploadedEvent(DomainEvent):
    media_asset_id: UUID
    storage_path: str
    checksum: str
