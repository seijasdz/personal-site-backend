import re
from dataclasses import dataclass

from shared.domain.exceptions.slug_errors import InvalidSlugError

_SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_MAX_LENGTH = 255


@dataclass(frozen=True)
class Slug:
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if not normalized:
            raise InvalidSlugError("Slug must not be empty.")
        if len(normalized) > _MAX_LENGTH:
            raise InvalidSlugError(f"Slug must not exceed {_MAX_LENGTH} characters.")
        if not _SLUG_PATTERN.fullmatch(normalized):
            raise InvalidSlugError(f"Invalid slug: {self.value!r}.")
        object.__setattr__(self, "value", normalized)
