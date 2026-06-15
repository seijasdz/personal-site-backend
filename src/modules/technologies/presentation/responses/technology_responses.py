from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from shared.domain.enums.technology_category import TechnologyCategory


class TechnologyResponse(BaseModel):
    technology_id: UUID
    name: str
    slug: str
    description: str | None
    website: str | None
    category: TechnologyCategory
    icon_media_id: UUID | None
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


class TechnologyListItemResponse(BaseModel):
    technology_id: UUID
    name: str
    slug: str
    category: TechnologyCategory
    icon_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


class TechnologyListResponse(BaseModel):
    items: list[TechnologyListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
