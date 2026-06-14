from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modules.auth.domain.exceptions.identity_errors import (
    SessionAlreadyRevokedError,
    SessionExpiredError,
)
from modules.auth.domain.value_objects.refresh_token_hash import RefreshTokenHash


class Session:
    def __init__(
        self,
        *,
        id: UUID,
        user_id: UUID,
        refresh_token_hash: RefreshTokenHash,
        expires_at: datetime,
        revoked_at: datetime | None,
        last_seen_at: datetime | None,
        created_at: datetime,
    ) -> None:
        self._id = id
        self._user_id = user_id
        self._refresh_token_hash = refresh_token_hash
        self._expires_at = expires_at
        self._revoked_at = revoked_at
        self._last_seen_at = last_seen_at
        self._created_at = created_at

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        user_id: UUID,
        refresh_token_hash: RefreshTokenHash,
        expires_at: datetime,
        created_at: datetime,
    ) -> Session:
        return cls(
            id=id,
            user_id=user_id,
            refresh_token_hash=refresh_token_hash,
            expires_at=expires_at,
            revoked_at=None,
            last_seen_at=None,
            created_at=created_at,
        )

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def user_id(self) -> UUID:
        return self._user_id

    @property
    def refresh_token_hash(self) -> RefreshTokenHash:
        return self._refresh_token_hash

    @property
    def expires_at(self) -> datetime:
        return self._expires_at

    @property
    def revoked_at(self) -> datetime | None:
        return self._revoked_at

    @property
    def last_seen_at(self) -> datetime | None:
        return self._last_seen_at

    @property
    def created_at(self) -> datetime:
        return self._created_at

    def is_revoked(self) -> bool:
        return self._revoked_at is not None

    def is_expired(self, *, at: datetime) -> bool:
        return at >= self._expires_at

    def is_usable(self, *, at: datetime) -> bool:
        return not self.is_revoked() and not self.is_expired(at=at)

    def revoke(self, *, at: datetime) -> None:
        if self.is_revoked():
            raise SessionAlreadyRevokedError("Session is already revoked.")
        self._revoked_at = at

    def record_last_seen(self, *, at: datetime) -> None:
        if self.is_revoked():
            raise SessionAlreadyRevokedError(
                "Cannot update last seen on a revoked session."
            )
        self._last_seen_at = at

    def rotate_refresh_token(
        self,
        *,
        refresh_token_hash: RefreshTokenHash,
        at: datetime,
    ) -> None:
        if self.is_revoked():
            raise SessionAlreadyRevokedError(
                "Cannot rotate refresh token on a revoked session."
            )
        if self.is_expired(at=at):
            raise SessionExpiredError(
                "Cannot rotate refresh token on an expired session."
            )
        self._refresh_token_hash = refresh_token_hash
        self._last_seen_at = at
