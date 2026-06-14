from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class AccessTokenClaims:
    subject_id: UUID
    role: str
    issued_at: datetime
    expires_at: datetime
    token_id: UUID
    token_type: str = "access"

    def __post_init__(self) -> None:
        if self.token_type != "access":
            raise ValueError("Access token claims must use token_type='access'")

        if self.expires_at <= self.issued_at:
            raise ValueError("expires_at must be after issued_at")
