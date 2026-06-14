from dataclasses import dataclass
from uuid import UUID

from modules.auth.domain.enums.user_role import UserRole


@dataclass(frozen=True)
class CurrentUser:
    id: UUID
    email: str
    display_name: str
    role: UserRole
    is_active: bool
