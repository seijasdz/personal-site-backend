from dataclasses import dataclass
from uuid import UUID

from shared.domain.enums.technology_category import TechnologyCategory


@dataclass(frozen=True)
class CreateTechnologyCommand:
    name: str
    category: TechnologyCategory
    actor_id: UUID
    slug: str | None = None
    description: str | None = None
    website: str | None = None
    icon_media_id: UUID | None = None


@dataclass(frozen=True)
class UpdateTechnologyCommand:
    technology_id: UUID
    name: str
    category: TechnologyCategory
    actor_id: UUID
    slug: str | None = None
    description: str | None = None
    website: str | None = None
    icon_media_id: UUID | None = None


@dataclass(frozen=True)
class DeleteTechnologyCommand:
    technology_id: UUID
    actor_id: UUID
