from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ServiceResponse(BaseModel):
    service_id: UUID
    title: str
    slug: str
    summary: str
    description: str
    icon_key: str
    display_order: int
    is_active: bool
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


class ServiceListItemResponse(BaseModel):
    service_id: UUID
    title: str
    slug: str
    icon_key: str
    display_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ServiceListResponse(BaseModel):
    items: list[ServiceListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
