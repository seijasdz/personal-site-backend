from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from shared.value_objects.call_to_action import CallToAction
from shared.value_objects.owner_links import OwnerLinks
from shared.value_objects.seo_meta import SeoMeta


@dataclass(frozen=True)
class SiteSettingsResult:
    site_settings_id: UUID
    site_name: str
    site_description: str
    site_url: str
    logo_media_id: UUID | None
    site_owner_media_id: UUID | None
    owner_links: OwnerLinks
    default_seo: SeoMeta
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class HomeConfigResult:
    home_config_id: UUID
    hero_title: str
    hero_subtitle: str
    hero_primary_cta: CallToAction
    hero_secondary_cta: CallToAction
    featured_projects_limit: int
    featured_posts_limit: int
    created_at: datetime
    updated_at: datetime
