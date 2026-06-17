from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class SeoMetaResponse(BaseModel):
    title: str
    description: str
    keywords: str
    og_image: str


class OwnerLinksResponse(BaseModel):
    facebook: str | None
    instagram: str | None
    x: str | None
    github: str | None
    linkedin: str | None
    upwork: str | None


class SiteSettingsResponse(BaseModel):
    site_settings_id: UUID
    site_name: str
    site_description: str
    site_url: str
    logo_media_id: UUID | None
    site_owner_media_id: UUID | None
    owner_links: OwnerLinksResponse
    default_seo: SeoMetaResponse
    created_at: datetime
    updated_at: datetime


class CallToActionResponse(BaseModel):
    label: str
    url: str
    target: str


class HomeConfigResponse(BaseModel):
    home_config_id: UUID
    hero_title: str
    hero_subtitle: str
    hero_primary_cta: CallToActionResponse
    hero_secondary_cta: CallToActionResponse
    featured_projects_limit: int
    featured_posts_limit: int
    created_at: datetime
    updated_at: datetime
