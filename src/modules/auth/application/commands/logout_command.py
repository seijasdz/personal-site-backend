from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class LogoutCommand:
    session_id: UUID
