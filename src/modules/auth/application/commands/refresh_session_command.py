from dataclasses import dataclass


@dataclass(frozen=True)
class RefreshSessionCommand:
    refresh_token: str
