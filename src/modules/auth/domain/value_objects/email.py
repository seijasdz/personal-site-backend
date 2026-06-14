import re
from dataclasses import dataclass

from modules.auth.domain.exceptions.identity_errors import InvalidEmailError

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_MAX_LENGTH = 320


@dataclass(frozen=True)
class Email:
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if not normalized:
            raise InvalidEmailError("Email must not be empty.")
        if len(normalized) > _MAX_LENGTH:
            raise InvalidEmailError(f"Email must not exceed {_MAX_LENGTH} characters.")
        if not _EMAIL_PATTERN.fullmatch(normalized):
            raise InvalidEmailError(f"Invalid email address: {self.value!r}.")
        object.__setattr__(self, "value", normalized)
