from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from pydantic import ValidationError
from tests.helpers.settings import make_test_settings

from core.config import Settings
from core.security import (
    Ed25519KeyLoader,
    ExpiredTokenError,
    InvalidTokenError,
    JwtTokenService,
    RefreshTokenGenerator,
    SignatureValidationError,
)


class FixedClock:
    def __init__(self, fixed_time: datetime) -> None:
        self._fixed_time = fixed_time

    def now(self) -> datetime:
        return self._fixed_time


@pytest.fixture
def jwt_settings() -> Settings:
    return make_test_settings()


@pytest.fixture
def jwt_key_material(jwt_settings: Settings):
    return Ed25519KeyLoader.load(
        signing_key_path=jwt_settings.jwt_signing_key_path,
        verifying_key_path=jwt_settings.jwt_verifying_key_path,
    )


@pytest.fixture
def jwt_token_service(jwt_settings: Settings, jwt_key_material) -> JwtTokenService:
    return JwtTokenService(
        settings=jwt_settings,
        key_material=jwt_key_material,
        clock=FixedClock(datetime.now(UTC)),
    )


def test_generate_and_validate_access_token(
    jwt_token_service: JwtTokenService,
) -> None:
    subject_id = uuid4()
    claims = jwt_token_service.build_access_token_claims(
        subject_id=subject_id,
        role="admin",
    )
    token = jwt_token_service.generate_access_token(claims)

    validated = jwt_token_service.validate_access_token(token)

    assert validated.subject_id == subject_id
    assert validated.role == "admin"
    assert validated.token_id == claims.token_id
    assert validated.issued_at.replace(microsecond=0) == claims.issued_at.replace(
        microsecond=0
    )
    assert validated.expires_at.replace(microsecond=0) == claims.expires_at.replace(
        microsecond=0
    )


def test_validate_access_token_rejects_tampered_signature(
    jwt_token_service: JwtTokenService,
) -> None:
    claims = jwt_token_service.build_access_token_claims(
        subject_id=uuid4(),
        role="editor",
    )
    token = jwt_token_service.generate_access_token(claims)
    header, payload, signature = token.split(".")
    tampered_signature = ("A" if signature[0] != "A" else "B") + signature[1:]
    tampered = f"{header}.{payload}.{tampered_signature}"

    with pytest.raises(SignatureValidationError):
        jwt_token_service.validate_access_token(tampered)


def test_validate_access_token_rejects_expired_token(
    jwt_settings: Settings,
    jwt_key_material,
) -> None:
    issued_at = datetime.now(UTC) - timedelta(hours=1)
    expires_at = issued_at + timedelta(minutes=15)
    service = JwtTokenService(
        settings=jwt_settings,
        key_material=jwt_key_material,
        clock=FixedClock(issued_at),
    )
    from core.security.jwt.claims import AccessTokenClaims

    claims = AccessTokenClaims(
        subject_id=uuid4(),
        role="admin",
        issued_at=issued_at,
        expires_at=expires_at,
        token_id=uuid4(),
    )
    token = service.generate_access_token(claims)

    with pytest.raises(ExpiredTokenError, match="expired"):
        service.validate_access_token(token)


def test_validate_access_token_rejects_non_access_token_type(
    jwt_token_service: JwtTokenService,
    jwt_key_material,
    jwt_settings: Settings,
) -> None:
    now = datetime.now(UTC)
    payload = {
        "sub": str(uuid4()),
        "role": "admin",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(hours=1)).timestamp()),
        "jti": str(uuid4()),
        "typ": "refresh",
        "iss": jwt_settings.jwt_issuer,
        "aud": jwt_settings.jwt_audience,
    }
    token = jwt.encode(
        payload,
        jwt_key_material.private_key,
        algorithm="EdDSA",
        headers={"typ": "JWT"},
    )

    with pytest.raises(InvalidTokenError, match="not an access token"):
        jwt_token_service.validate_access_token(token)


def test_refresh_token_generator_produces_unique_values() -> None:
    first = RefreshTokenGenerator.generate()
    second = RefreshTokenGenerator.generate()

    assert first
    assert second
    assert first != second


def test_refresh_token_generator_rejects_invalid_byte_length() -> None:
    with pytest.raises(ValueError, match="byte_length"):
        RefreshTokenGenerator.generate(byte_length=0)


def test_jwt_token_service_exposes_refresh_token_ttl(
    jwt_token_service: JwtTokenService,
    jwt_settings: Settings,
) -> None:
    assert jwt_token_service.refresh_token_ttl == timedelta(
        seconds=jwt_settings.jwt_refresh_token_ttl_seconds
    )


def test_access_token_claims_reject_invalid_window() -> None:
    issued_at = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)

    with pytest.raises(ValueError, match="expires_at must be after issued_at"):
        from core.security.jwt.claims import AccessTokenClaims

        AccessTokenClaims(
            subject_id=uuid4(),
            role="admin",
            issued_at=issued_at,
            expires_at=issued_at,
            token_id=uuid4(),
        )


def test_settings_reject_mismatched_ed25519_key_pair(tmp_path) -> None:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519

    other_private = ed25519.Ed25519PrivateKey.generate()
    other_public = other_private.public_key()
    mismatched_public = tmp_path / "mismatched.pem"
    mismatched_public.write_bytes(
        other_public.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )

    with pytest.raises(ValidationError):
        make_test_settings(jwt_verifying_key_path=mismatched_public)
