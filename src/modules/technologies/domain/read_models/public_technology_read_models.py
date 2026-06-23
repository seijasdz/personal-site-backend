from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.domain.enums.technology_category import TechnologyCategory


@dataclass(frozen=True)
class PublicTechnologyDetailReadModel:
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
class PublicTechnologyListItemReadModel:
    id: UUID
    name: str
    slug: str
    category: TechnologyCategory
    icon_media_id: UUID | None
    created_at: datetime
    updated_at: datetime
