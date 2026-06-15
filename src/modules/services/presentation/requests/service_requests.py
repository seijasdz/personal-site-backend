from pydantic import BaseModel, Field


class CreateServiceRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    summary: str = Field(min_length=1)
    description: str = Field(min_length=1)
    icon_key: str = Field(min_length=1, max_length=100)
    display_order: int = Field(ge=0)
    is_active: bool
    slug: str | None = Field(default=None, max_length=255)


class UpdateServiceRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    summary: str = Field(min_length=1)
    description: str = Field(min_length=1)
    icon_key: str = Field(min_length=1, max_length=100)
    display_order: int = Field(ge=0)
    is_active: bool
    slug: str | None = Field(default=None, max_length=255)
