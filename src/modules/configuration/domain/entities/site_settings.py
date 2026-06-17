from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modules.configuration.domain.constants import SITE_SETTINGS_SINGLETON_ID
from modules.configuration.domain.exceptions.configuration_errors import (
    InvalidSiteSettingsError,
)
from shared.value_objects.owner_links import OwnerLinks, normalize_owner_links
from shared.value_objects.seo_meta import SeoMeta


class SiteSettings:
    def __init__(
        self,
        *,
        id: UUID,
        site_name: str,
        site_description: str,
        site_url: str,
        logo_media_id: UUID | None,
        site_owner_media_id: UUID | None,
        owner_links: OwnerLinks,
        default_seo: SeoMeta,
        created_at: datetime,
        updated_at: datetime,
    ) -> None:
        self._id = id
        self._site_name = _normalize_required_text(site_name, "site_name")
        self._site_description = _normalize_required_text(
            site_description,
            "site_description",
        )
        self._site_url = _normalize_required_text(site_url, "site_url")
        self._logo_media_id = logo_media_id
        self._site_owner_media_id = site_owner_media_id
        try:
            self._owner_links = normalize_owner_links(
                facebook=owner_links.facebook,
                instagram=owner_links.instagram,
                x=owner_links.x,
                github=owner_links.github,
                linkedin=owner_links.linkedin,
                upwork=owner_links.upwork,
            )
        except ValueError as error:
            raise InvalidSiteSettingsError(str(error)) from error
        self._default_seo = default_seo
        self._created_at = created_at
        self._updated_at = updated_at

    @classmethod
    def create(
        cls,
        *,
        site_name: str,
        site_description: str,
        site_url: str,
        logo_media_id: UUID | None,
        site_owner_media_id: UUID | None,
        owner_links: OwnerLinks,
        default_seo: SeoMeta,
        created_at: datetime,
    ) -> SiteSettings:
        return cls(
            id=SITE_SETTINGS_SINGLETON_ID,
            site_name=site_name,
            site_description=site_description,
            site_url=site_url,
            logo_media_id=logo_media_id,
            site_owner_media_id=site_owner_media_id,
            owner_links=owner_links,
            default_seo=default_seo,
            created_at=created_at,
            updated_at=created_at,
        )

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def site_name(self) -> str:
        return self._site_name

    @property
    def site_description(self) -> str:
        return self._site_description

    @property
    def site_url(self) -> str:
        return self._site_url

    @property
    def logo_media_id(self) -> UUID | None:
        return self._logo_media_id

    @property
    def site_owner_media_id(self) -> UUID | None:
        return self._site_owner_media_id

    @property
    def owner_links(self) -> OwnerLinks:
        return self._owner_links

    @property
    def default_seo(self) -> SeoMeta:
        return self._default_seo

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    def update(
        self,
        *,
        site_name: str,
        site_description: str,
        site_url: str,
        logo_media_id: UUID | None,
        site_owner_media_id: UUID | None,
        owner_links: OwnerLinks,
        default_seo: SeoMeta,
        updated_at: datetime,
    ) -> None:
        self._site_name = _normalize_required_text(site_name, "site_name")
        self._site_description = _normalize_required_text(
            site_description,
            "site_description",
        )
        self._site_url = _normalize_required_text(site_url, "site_url")
        self._logo_media_id = logo_media_id
        self._site_owner_media_id = site_owner_media_id
        try:
            self._owner_links = normalize_owner_links(
                facebook=owner_links.facebook,
                instagram=owner_links.instagram,
                x=owner_links.x,
                github=owner_links.github,
                linkedin=owner_links.linkedin,
                upwork=owner_links.upwork,
            )
        except ValueError as error:
            raise InvalidSiteSettingsError(str(error)) from error
        self._default_seo = default_seo
        self._updated_at = updated_at


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidSiteSettingsError(f"{field_name} must not be empty.")
    return normalized
