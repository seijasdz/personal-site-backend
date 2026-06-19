from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel


class PublicExperienceTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class PublicExperienceListItemResponse(BaseModel):
    id: UUID
    company: str
    company_url: str | None
    position: str
    description: str
    start_date: date
    end_date: date | None
    is_current: bool
    display_order: int
    logo_media_id: UUID | None
    technologies: list[PublicExperienceTechnologyResponse]
    created_at: datetime
    updated_at: datetime


class PublicExperienceListResponse(BaseModel):
    items: list[PublicExperienceListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
