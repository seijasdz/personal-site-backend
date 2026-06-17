from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from shared.domain.enums.publication_status import PublicationStatus


class UploadMediaResponse(BaseModel):
    media_id: UUID
    storage_path: str
    filename: str
    mime_type: str
    size: int
    checksum: str
    created_at: datetime


class MediaListItemResponse(BaseModel):
    media_id: UUID
    filename: str
    mime_type: str
    size: int
    width: int | None
    height: int | None
    alt_text: str | None
    publication_status: PublicationStatus
    created_at: datetime


class MediaAssetResponse(BaseModel):
    media_id: UUID
    filename: str
    mime_type: str
    size: int
    width: int | None
    height: int | None
    alt_text: str | None
    publication_status: PublicationStatus
    created_at: datetime
    updated_at: datetime


class MediaListResponse(BaseModel):
    items: list[MediaListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
