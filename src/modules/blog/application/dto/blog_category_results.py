from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class BlogCategoryResult:
    category_id: UUID
    name: str
    slug: str
    description: str | None
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class BlogCategoryListItemResult:
    category_id: UUID
    name: str
    slug: str
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class BlogCategoryListResult:
    items: list[BlogCategoryListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
