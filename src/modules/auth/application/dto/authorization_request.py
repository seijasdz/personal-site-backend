from dataclasses import dataclass

from modules.auth.domain.enums.user_role import UserRole


@dataclass(frozen=True)
class AuthorizationRequest:
    subject_role: UserRole
    required_role: UserRole
