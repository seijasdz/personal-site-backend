from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class BlogTagResponse(BaseModel):
    tag_id: UUID
    name: str
    slug: str
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


class BlogTagListItemResponse(BaseModel):
    tag_id: UUID
    name: str
    slug: str
    created_at: datetime
    updated_at: datetime


class BlogTagListResponse(BaseModel):
    items: list[BlogTagListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
