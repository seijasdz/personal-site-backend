from dataclasses import dataclass

from modules.auth.domain.exceptions.identity_errors import InvalidPasswordHashError


@dataclass(frozen=True)
class PasswordHash:
    value: str

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise InvalidPasswordHashError("Password hash must not be empty.")
