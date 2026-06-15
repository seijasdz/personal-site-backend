from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class UploadMediaResult:
    media_id: UUID
    storage_path: str
    filename: str
    mime_type: str
    size: int
    checksum: str
    created_at: datetime
