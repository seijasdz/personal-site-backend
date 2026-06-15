from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class ServiceResult:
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


@dataclass(frozen=True)
class ServiceListItemResult:
    service_id: UUID
    title: str
    slug: str
    icon_key: str
    display_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ServiceListResult:
    items: list[ServiceListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
