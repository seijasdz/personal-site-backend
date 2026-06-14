from dataclasses import dataclass

from modules.auth.domain.exceptions.identity_errors import InvalidRefreshTokenHashError


@dataclass(frozen=True)
class RefreshTokenHash:
    value: str

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise InvalidRefreshTokenHashError("Refresh token hash must not be empty.")
