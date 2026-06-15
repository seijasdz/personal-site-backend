from collections.abc import AsyncIterator
from dataclasses import dataclass


@dataclass(frozen=True)
class StorageObject:
    content: AsyncIterator[bytes]
    content_type: str
    content_length: int | None
