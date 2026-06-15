from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from core.storage.storage_object import StorageObject


@dataclass(frozen=True)
class GetMediaResult:
    media_id: UUID
    storage_path: str
    filename: str
    mime_type: str
    size: int
    width: int | None
    height: int | None
    checksum: str
    metadata: dict[str, Any]
    alt_text: str | None
    created_at: datetime
    updated_at: datetime
    storage_object: StorageObject
