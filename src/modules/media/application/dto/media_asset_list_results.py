from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class MediaAssetListItemResult:
    media_id: UUID
    filename: str
    mime_type: str
    size: int
    width: int | None
    height: int | None
    alt_text: str | None
    created_at: datetime


@dataclass(frozen=True)
class MediaAssetListResult:
    items: list[MediaAssetListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
