from modules.configuration.domain.entities.home_config import HomeConfig
from modules.configuration.domain.entities.site_settings import SiteSettings
from modules.configuration.infrastructure.database.configuration_models import (
    HomeConfigModel,
    SiteSettingsModel,
)
from shared.value_objects.call_to_action import CallToAction
from shared.value_objects.owner_links import OwnerLinks
from shared.value_objects.seo_meta import SeoMeta


class SiteSettingsMapper:
    @staticmethod
    def to_domain(model: SiteSettingsModel) -> SiteSettings:
        seo_meta_data = model.default_seo or {}
        return SiteSettings(
            id=model.id,
            site_name=model.site_name,
            site_description=model.site_description,
            site_url=model.site_url,
            logo_media_id=model.logo_media_id,
            site_owner_media_id=model.site_owner_media_id,
            owner_links=OwnerLinks.from_dict(model.owner_links),
            default_seo=SeoMeta(
                title=seo_meta_data.get("title", ""),
                description=seo_meta_data.get("description", ""),
                keywords=seo_meta_data.get("keywords", ""),
                og_image=seo_meta_data.get("og_image", ""),
            ),
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: SiteSettings) -> SiteSettingsModel:
        return SiteSettingsModel(
            id=entity.id,
            site_name=entity.site_name,
            site_description=entity.site_description,
            site_url=entity.site_url,
            logo_media_id=entity.logo_media_id,
            site_owner_media_id=entity.site_owner_media_id,
            owner_links=entity.owner_links.to_dict(),
            default_seo=_seo_meta_to_dict(entity.default_seo),
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    @staticmethod
    def update_model(model: SiteSettingsModel, entity: SiteSettings) -> None:
        model.site_name = entity.site_name
        model.site_description = entity.site_description
        model.site_url = entity.site_url
        model.logo_media_id = entity.logo_media_id
        model.site_owner_media_id = entity.site_owner_media_id
        model.owner_links = entity.owner_links.to_dict()
        model.default_seo = _seo_meta_to_dict(entity.default_seo)
        model.updated_at = entity.updated_at


class HomeConfigMapper:
    @staticmethod
    def to_domain(model: HomeConfigModel) -> HomeConfig:
        return HomeConfig(
            id=model.id,
            hero_title=model.hero_title,
            hero_subtitle=model.hero_subtitle,
            hero_primary_cta=_cta_to_domain(model.hero_primary_cta),
            hero_secondary_cta=_cta_to_domain(model.hero_secondary_cta),
            featured_projects_limit=model.featured_projects_limit,
            featured_posts_limit=model.featured_posts_limit,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: HomeConfig) -> HomeConfigModel:
        return HomeConfigModel(
            id=entity.id,
            hero_title=entity.hero_title,
            hero_subtitle=entity.hero_subtitle,
            hero_primary_cta=_cta_to_dict(entity.hero_primary_cta),
            hero_secondary_cta=_cta_to_dict(entity.hero_secondary_cta),
            featured_projects_limit=entity.featured_projects_limit,
            featured_posts_limit=entity.featured_posts_limit,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    @staticmethod
    def update_model(model: HomeConfigModel, entity: HomeConfig) -> None:
        model.hero_title = entity.hero_title
        model.hero_subtitle = entity.hero_subtitle
        model.hero_primary_cta = _cta_to_dict(entity.hero_primary_cta)
        model.hero_secondary_cta = _cta_to_dict(entity.hero_secondary_cta)
        model.featured_projects_limit = entity.featured_projects_limit
        model.featured_posts_limit = entity.featured_posts_limit
        model.updated_at = entity.updated_at


def _seo_meta_to_dict(seo_meta: SeoMeta) -> dict[str, str]:
    return {
        "title": seo_meta.title,
        "description": seo_meta.description,
        "keywords": seo_meta.keywords,
        "og_image": seo_meta.og_image,
    }


def _cta_to_dict(call_to_action: CallToAction) -> dict[str, str]:
    return {
        "label": call_to_action.label,
        "url": call_to_action.url,
        "target": call_to_action.target,
    }


def _cta_to_domain(data: dict | None) -> CallToAction:
    payload = data or {}
    return CallToAction(
        label=payload.get("label", ""),
        url=payload.get("url", ""),
        target=payload.get("target", ""),
    )
