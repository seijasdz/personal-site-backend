from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class UploadMediaCommand:
    content: bytes
    filename: str
    mime_type: str
    width: int | None = None
    height: int | None = None
    alt_text: str | None = None
    metadata: dict[str, Any] | None = None
