from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class BlogCategoryResponse(BaseModel):
    category_id: UUID
    name: str
    slug: str
    description: str | None
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


class BlogCategoryListItemResponse(BaseModel):
    category_id: UUID
    name: str
    slug: str
    created_at: datetime
    updated_at: datetime


class BlogCategoryListResponse(BaseModel):
    items: list[BlogCategoryListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
