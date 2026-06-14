from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr

from modules.auth.domain.enums.user_role import UserRole


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    access_token_expires_at: datetime
    session_id: UUID


class RefreshResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    access_token_expires_at: datetime


class CurrentUserResponse(BaseModel):
    id: UUID
    email: EmailStr
    display_name: str
    role: UserRole
    is_active: bool
