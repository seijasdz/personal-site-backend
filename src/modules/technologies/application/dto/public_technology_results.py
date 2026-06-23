from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.technology_category import TechnologyCategory


@dataclass(frozen=True)
class PublicTechnologyResult:
    id: UUID
    name: str
    slug: str
    description: str | None
    website: str | None
    category: TechnologyCategory
    icon_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicTechnologyListItemResult:
    id: UUID
    name: str
    slug: str
    category: TechnologyCategory
    icon_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class PublicTechnologyListResult:
    items: list[PublicTechnologyListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
