from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class OwnerLinks:
    facebook: str | None = None
    instagram: str | None = None
    x: str | None = None
    github: str | None = None
    linkedin: str | None = None
    upwork: str | None = None

    @classmethod
    def from_dict(cls, data: dict | None) -> OwnerLinks:
        payload = data or {}
        return cls(
            facebook=_read_optional_link(payload, "facebook"),
            instagram=_read_optional_link(payload, "instagram"),
            x=_read_optional_link(payload, "x"),
            github=_read_optional_link(payload, "github"),
            linkedin=_read_optional_link(payload, "linkedin"),
            upwork=_read_optional_link(payload, "upwork"),
        )

    def to_dict(self) -> dict[str, str]:
        return {
            key: value
            for key, value in (
                ("facebook", self.facebook),
                ("instagram", self.instagram),
                ("x", self.x),
                ("github", self.github),
                ("linkedin", self.linkedin),
                ("upwork", self.upwork),
            )
            if value is not None
        }


def normalize_owner_links(
    *,
    facebook: str | None,
    instagram: str | None,
    x: str | None,
    github: str | None,
    linkedin: str | None,
    upwork: str | None,
) -> OwnerLinks:
    return OwnerLinks(
        facebook=_normalize_optional_url(facebook, "owner_links.facebook"),
        instagram=_normalize_optional_url(instagram, "owner_links.instagram"),
        x=_normalize_optional_url(x, "owner_links.x"),
        github=_normalize_optional_url(github, "owner_links.github"),
        linkedin=_normalize_optional_url(linkedin, "owner_links.linkedin"),
        upwork=_normalize_optional_url(upwork, "owner_links.upwork"),
    )


def _read_optional_link(payload: dict, key: str) -> str | None:
    value = payload.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"owner_links.{key} must be a string.")
    return value.strip() or None


def _normalize_optional_url(value: str | None, field_name: str) -> str | None:
    if value is None:
        return None

    normalized = value.strip()
    if not normalized:
        return None

    parsed = urlparse(normalized)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"{field_name} must be a valid http or https URL.")

    return normalized
