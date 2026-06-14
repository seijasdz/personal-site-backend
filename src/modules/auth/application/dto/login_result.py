from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class LoginResult:
    access_token: str
    refresh_token: str
    access_token_expires_at: datetime
    session_id: UUID
