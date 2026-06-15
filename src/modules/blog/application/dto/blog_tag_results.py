from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class BlogTagResult:
    tag_id: UUID
    name: str
    slug: str
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class BlogTagListItemResult:
    tag_id: UUID
    name: str
    slug: str
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class BlogTagListResult:
    items: list[BlogTagListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
