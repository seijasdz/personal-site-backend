from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel


class ExperienceTechnologyResponse(BaseModel):
    technology_id: UUID
    display_order: int


class ExperienceResponse(BaseModel):
    experience_id: UUID
    company: str
    company_url: str | None
    position: str
    description: str
    start_date: date
    end_date: date | None
    is_current: bool
    display_order: int
    logo_media_id: UUID | None
    technologies: list[ExperienceTechnologyResponse]
    created_by: UUID
    updated_by: UUID
    created_at: datetime
    updated_at: datetime


class ExperienceListItemResponse(BaseModel):
    experience_id: UUID
    company: str
    position: str
    start_date: date
    end_date: date | None
    is_current: bool
    display_order: int
    created_at: datetime
    updated_at: datetime


class ExperienceListResponse(BaseModel):
    items: list[ExperienceListItemResponse]
    page: int
    page_size: int
    total: int
    pages: int
