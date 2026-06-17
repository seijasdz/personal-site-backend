from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.publication_status import PublicationStatus


@dataclass(frozen=True)
class MediaAssetListItemResult:
    media_id: UUID
    filename: str
    mime_type: str
    size: int
    width: int | None
    height: int | None
    alt_text: str | None
    publication_status: PublicationStatus
    created_at: datetime


@dataclass(frozen=True)
class MediaAssetListResult:
    items: list[MediaAssetListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
