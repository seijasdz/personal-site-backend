from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class UploadMediaResponse(BaseModel):
    media_id: UUID
    storage_path: str
    filename: str
    mime_type: str
    size: int
    checksum: str
    created_at: datetime
