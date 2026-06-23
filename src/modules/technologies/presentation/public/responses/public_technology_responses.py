from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from shared.domain.enums.technology_category import TechnologyCategory


class PublicTechnologyResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: str | None
    website: str | None
    category: TechnologyCategory
    icon_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


class PublicTechnologyListItemResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    category: TechnologyCategory
    icon_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


class PublicTechnologyListResponse(BaseModel):
    items: list[PublicTechnologyListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
