from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from shared.presentation.uuid_form import normalize_optional_uuid


class OwnerLinksRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    facebook: str | None = None
    instagram: str | None = None
    x: str | None = None
    github: str | None = None
    linkedin: str | None = None
    upwork: str | None = None


class SeoMetaRequest(BaseModel):
    title: str = ""
    description: str = ""
    keywords: str = ""
    og_image: str = ""


class UpdateSiteSettingsRequest(BaseModel):
    site_name: str = Field(min_length=1, max_length=255)
    site_description: str = Field(min_length=1)
    site_url: str = Field(min_length=1)
    logo_media_id: UUID | None = None
    site_owner_media_id: UUID | None = None
    owner_links: OwnerLinksRequest = Field(default_factory=OwnerLinksRequest)
    default_seo: SeoMetaRequest

    @field_validator("logo_media_id", mode="before")
    @classmethod
    def normalize_logo_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)

    @field_validator("site_owner_media_id", mode="before")
    @classmethod
    def normalize_site_owner_media_id(cls, value: object) -> object:
        return normalize_optional_uuid(value)


class CallToActionRequest(BaseModel):
    label: str = Field(min_length=1)
    url: str = Field(min_length=1)
    target: str = Field(min_length=1)


class UpdateHomeConfigRequest(BaseModel):
    hero_title: str = Field(min_length=1, max_length=255)
    hero_subtitle: str = Field(min_length=1)
    hero_primary_cta: CallToActionRequest
    hero_secondary_cta: CallToActionRequest
    featured_projects_limit: int = Field(ge=0)
    featured_posts_limit: int = Field(ge=0)
