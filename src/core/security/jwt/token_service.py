from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidSignatureError, PyJWTError

from core.config.settings import Settings
from core.security.clock import Clock, SystemClock
from core.security.ed25519_keys import Ed25519KeyMaterial
from core.security.exceptions import (
    ExpiredTokenError,
    InvalidTokenError,
    SignatureValidationError,
)
from core.security.jwt.claims import AccessTokenClaims


class JwtTokenService:
    _ACCESS_TOKEN_TYPE = "access"

    def __init__(
        self,
        *,
        settings: Settings,
        key_material: Ed25519KeyMaterial,
        clock: Clock | None = None,
    ) -> None:
        self._settings = settings
        self._key_material = key_material
        self._clock = clock or SystemClock()

    @property
    def refresh_token_ttl(self) -> timedelta:
        return timedelta(seconds=self._settings.jwt_refresh_token_ttl_seconds)

    def build_access_token_claims(
        self,
        *,
        subject_id: UUID,
        role: str,
    ) -> AccessTokenClaims:
        issued_at = self._clock.now()
        expires_at = issued_at + timedelta(
            seconds=self._settings.jwt_access_token_ttl_seconds
        )
        return AccessTokenClaims(
            subject_id=subject_id,
            role=role,
            issued_at=issued_at,
            expires_at=expires_at,
            token_id=uuid4(),
        )

    def generate_access_token(self, claims: AccessTokenClaims) -> str:
        payload = {
            "sub": str(claims.subject_id),
            "role": claims.role,
            "iat": int(claims.issued_at.timestamp()),
            "exp": int(claims.expires_at.timestamp()),
            "jti": str(claims.token_id),
            "typ": self._ACCESS_TOKEN_TYPE,
            "iss": self._settings.jwt_issuer,
            "aud": self._settings.jwt_audience,
        }
        return jwt.encode(
            payload,
            self._key_material.private_key,
            algorithm="EdDSA",
            headers={"typ": "JWT"},
        )

    def validate_access_token(self, token: str) -> AccessTokenClaims:
        try:
            payload = jwt.decode(
                token,
                self._key_material.public_key,
                algorithms=["EdDSA"],
                audience=self._settings.jwt_audience,
                issuer=self._settings.jwt_issuer,
            )
        except ExpiredSignatureError as exc:
            raise ExpiredTokenError("Access token has expired") from exc
        except InvalidSignatureError as exc:
            raise SignatureValidationError("Access token signature is invalid") from exc
        except PyJWTError as exc:
            raise InvalidTokenError("Access token is invalid") from exc

        token_type = payload.get("typ")
        if token_type != self._ACCESS_TOKEN_TYPE:
            raise InvalidTokenError("Token is not an access token")

        try:
            subject_id = UUID(str(payload["sub"]))
            token_id = UUID(str(payload["jti"]))
            role = str(payload["role"])
            issued_at = _timestamp_to_datetime(int(payload["iat"]))
            expires_at = _timestamp_to_datetime(int(payload["exp"]))
        except (KeyError, TypeError, ValueError) as exc:
            raise InvalidTokenError("Access token claims are invalid") from exc

        return AccessTokenClaims(
            subject_id=subject_id,
            role=role,
            issued_at=issued_at,
            expires_at=expires_at,
            token_id=token_id,
        )


def _timestamp_to_datetime(timestamp: int) -> datetime:
    return datetime.fromtimestamp(timestamp, tz=UTC)
