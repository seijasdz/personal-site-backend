from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class RefreshSessionResult:
    access_token: str
    refresh_token: str
    access_token_expires_at: datetime
