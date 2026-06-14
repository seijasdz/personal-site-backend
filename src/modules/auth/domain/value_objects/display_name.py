from dataclasses import dataclass

from modules.auth.domain.exceptions.identity_errors import InvalidDisplayNameError

_MAX_LENGTH = 120


@dataclass(frozen=True)
class DisplayName:
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip()
        if not normalized:
            raise InvalidDisplayNameError("Display name must not be empty.")
        if len(normalized) > _MAX_LENGTH:
            raise InvalidDisplayNameError(
                f"Display name must not exceed {_MAX_LENGTH} characters."
            )
        object.__setattr__(self, "value", normalized)
