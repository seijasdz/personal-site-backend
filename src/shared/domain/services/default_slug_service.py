import re
import unicodedata

from shared.domain.contracts.slug_service import SlugService
from shared.domain.exceptions.slug_errors import InvalidSlugError
from shared.value_objects.slug import Slug

_NON_SLUG_CHARACTERS = re.compile(r"[^a-z0-9]+")
_CONSECUTIVE_HYPHENS = re.compile(r"-+")


class DefaultSlugService(SlugService):
    def normalize(self, text: str) -> Slug:
        return self.generate_from_text(text)

    def generate_from_text(self, text: str) -> Slug:
        candidate = _normalize_slug_text(text)
        if not candidate:
            raise InvalidSlugError("Slug source text cannot produce a valid slug.")
        return Slug(candidate)


def _normalize_slug_text(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text.strip())
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    slug = _NON_SLUG_CHARACTERS.sub("-", ascii_text.lower())
    slug = _CONSECUTIVE_HYPHENS.sub("-", slug).strip("-")
    return slug
