from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modules.configuration.domain.constants import HOME_CONFIG_SINGLETON_ID
from modules.configuration.domain.exceptions.configuration_errors import (
    InvalidCallToActionError,
    InvalidHomeConfigError,
)
from shared.value_objects.call_to_action import CallToAction


class HomeConfig:
    def __init__(
        self,
        *,
        id: UUID,
        hero_title: str,
        hero_subtitle: str,
        hero_primary_cta: CallToAction,
        hero_secondary_cta: CallToAction,
        featured_projects_limit: int,
        featured_posts_limit: int,
        created_at: datetime,
        updated_at: datetime,
    ) -> None:
        self._id = id
        self._hero_title = _normalize_required_text(hero_title, "hero_title")
        self._hero_subtitle = _normalize_required_text(
            hero_subtitle,
            "hero_subtitle",
        )
        self._hero_primary_cta = _normalize_call_to_action(hero_primary_cta)
        self._hero_secondary_cta = _normalize_call_to_action(hero_secondary_cta)
        self._featured_projects_limit = _normalize_featured_limit(
            featured_projects_limit,
            "featured_projects_limit",
        )
        self._featured_posts_limit = _normalize_featured_limit(
            featured_posts_limit,
            "featured_posts_limit",
        )
        self._created_at = created_at
        self._updated_at = updated_at

    @classmethod
    def create(
        cls,
        *,
        hero_title: str,
        hero_subtitle: str,
        hero_primary_cta: CallToAction,
        hero_secondary_cta: CallToAction,
        featured_projects_limit: int,
        featured_posts_limit: int,
        created_at: datetime,
    ) -> HomeConfig:
        return cls(
            id=HOME_CONFIG_SINGLETON_ID,
            hero_title=hero_title,
            hero_subtitle=hero_subtitle,
            hero_primary_cta=hero_primary_cta,
            hero_secondary_cta=hero_secondary_cta,
            featured_projects_limit=featured_projects_limit,
            featured_posts_limit=featured_posts_limit,
            created_at=created_at,
            updated_at=created_at,
        )

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def hero_title(self) -> str:
        return self._hero_title

    @property
    def hero_subtitle(self) -> str:
        return self._hero_subtitle

    @property
    def hero_primary_cta(self) -> CallToAction:
        return self._hero_primary_cta

    @property
    def hero_secondary_cta(self) -> CallToAction:
        return self._hero_secondary_cta

    @property
    def featured_projects_limit(self) -> int:
        return self._featured_projects_limit

    @property
    def featured_posts_limit(self) -> int:
        return self._featured_posts_limit

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    def update(
        self,
        *,
        hero_title: str,
        hero_subtitle: str,
        hero_primary_cta: CallToAction,
        hero_secondary_cta: CallToAction,
        featured_projects_limit: int,
        featured_posts_limit: int,
        updated_at: datetime,
    ) -> None:
        self._hero_title = _normalize_required_text(hero_title, "hero_title")
        self._hero_subtitle = _normalize_required_text(
            hero_subtitle,
            "hero_subtitle",
        )
        self._hero_primary_cta = _normalize_call_to_action(hero_primary_cta)
        self._hero_secondary_cta = _normalize_call_to_action(hero_secondary_cta)
        self._featured_projects_limit = _normalize_featured_limit(
            featured_projects_limit,
            "featured_projects_limit",
        )
        self._featured_posts_limit = _normalize_featured_limit(
            featured_posts_limit,
            "featured_posts_limit",
        )
        self._updated_at = updated_at


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidHomeConfigError(f"{field_name} must not be empty.")
    return normalized


def _normalize_featured_limit(value: int, field_name: str) -> int:
    if value < 0:
        raise InvalidHomeConfigError(
            f"{field_name} must be greater than or equal to 0."
        )
    return value


def _normalize_call_to_action(value: CallToAction) -> CallToAction:
    label = value.label.strip()
    url = value.url.strip()
    target = value.target.strip()
    if not label:
        raise InvalidCallToActionError("CallToAction label must not be empty.")
    if not url:
        raise InvalidCallToActionError("CallToAction url must not be empty.")
    if not target:
        raise InvalidCallToActionError("CallToAction target must not be empty.")
    return CallToAction(label=label, url=url, target=target)
