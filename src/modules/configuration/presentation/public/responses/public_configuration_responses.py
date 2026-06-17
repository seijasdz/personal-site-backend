from uuid import UUID

from pydantic import BaseModel

from modules.configuration.presentation.responses.configuration_responses import (
    SeoMetaResponse,
    OwnerLinksResponse,
)


class PublicSiteSettingsResponse(BaseModel):
    site_name: str
    site_description: str
    site_url: str
    logo_media_id: UUID | None
    site_owner_media_id: UUID | None
    owner_links: OwnerLinksResponse
    default_seo: SeoMetaResponse
