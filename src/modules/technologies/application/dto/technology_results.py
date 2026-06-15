from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.technology_category import TechnologyCategory


@dataclass(frozen=True)
class TechnologyResult:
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


@dataclass(frozen=True)
class TechnologyListItemResult:
    technology_id: UUID
    name: str
    slug: str
    category: TechnologyCategory
    icon_media_id: UUID | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class TechnologyListResult:
    items: list[TechnologyListItemResult]
    page: int
    page_size: int
    total: int
    pages: int
