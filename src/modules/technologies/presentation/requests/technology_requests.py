from pydantic import BaseModel, Field

from shared.domain.enums.technology_category import TechnologyCategory


class CreateTechnologyRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    category: TechnologyCategory
    slug: str | None = Field(default=None, max_length=255)
    description: str | None = None
    website: str | None = None
    icon_media_id: str | None = None


class UpdateTechnologyRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    category: TechnologyCategory
    slug: str | None = Field(default=None, max_length=255)
    description: str | None = None
    website: str | None = None
    icon_media_id: str | None = None
