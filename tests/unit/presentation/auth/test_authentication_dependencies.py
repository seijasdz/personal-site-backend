from datetime import UTC, datetime
from typing import cast
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from tests.helpers.settings import make_test_settings
from tests.unit.auth.application.conftest import FakeUserRepository
from tests.unit.auth.conftest import UserFactory

from core.security import Ed25519KeyLoader, JwtTokenService
from modules.auth.application.exceptions.authentication_errors import InactiveUserError
from modules.auth.domain.enums.user_role import UserRole
from modules.auth.presentation.dependencies.authentication import (
    get_access_token_claims,
    get_current_user,
)


class FixedClock:
    def __init__(self, fixed_time: datetime) -> None:
        self._fixed_time = fixed_time

    def now(self) -> datetime:
        return self._fixed_time


@pytest.fixture
def jwt_token_service() -> JwtTokenService:
    settings = make_test_settings()
    key_material = Ed25519KeyLoader.load(
        signing_key_path=settings.jwt_signing_key_path,
        verifying_key_path=settings.jwt_verifying_key_path,
    )
    return JwtTokenService(
        settings=settings,
        key_material=key_material,
        clock=FixedClock(datetime.now(UTC)),
    )


@pytest.mark.asyncio
async def test_get_access_token_claims_validates_bearer_token(
    jwt_token_service: JwtTokenService,
) -> None:
    subject_id = uuid4()
    claims = jwt_token_service.build_access_token_claims(
        subject_id=subject_id,
        role=UserRole.ADMIN.value,
    )
    token = jwt_token_service.generate_access_token(claims)
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

    validated = await get_access_token_claims(
        credentials=credentials,
        jwt_token_service=jwt_token_service,
    )

    assert validated.subject_id == subject_id
    assert validated.role == UserRole.ADMIN.value


@pytest.mark.asyncio
async def test_get_access_token_claims_rejects_missing_credentials(
    jwt_token_service: JwtTokenService,
) -> None:
    with pytest.raises(HTTPException) as exc_info:
        await get_access_token_claims(
            credentials=None,
            jwt_token_service=jwt_token_service,
        )

    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_get_access_token_claims_rejects_invalid_token(
    jwt_token_service: JwtTokenService,
) -> None:
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="invalid-token",
    )

    with pytest.raises(HTTPException) as exc_info:
        await get_access_token_claims(
            credentials=credentials,
            jwt_token_service=jwt_token_service,
        )

    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_returns_active_user(
    jwt_token_service: JwtTokenService,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user = UserFactory.build(
        email="me@example.com",
        display_name="Me User",
        role=UserRole.EDITOR,
        created_at=datetime.now(UTC),
    )
    claims = jwt_token_service.build_access_token_claims(
        subject_id=user.id,
        role=user.role.value,
    )

    class FakeSession:
        pass

    monkeypatch.setattr(
        "modules.auth.presentation.dependencies.authentication.build_user_repository",
        lambda _session: FakeUserRepository([user]),
    )

    current_user = await get_current_user(
        claims=claims,
        session=cast(AsyncSession, FakeSession()),
    )

    assert current_user.id == user.id
    assert current_user.email == "me@example.com"
    assert current_user.display_name == "Me User"
    assert current_user.role == UserRole.EDITOR
    assert current_user.is_active is True


@pytest.mark.asyncio
async def test_get_current_user_rejects_missing_user(
    jwt_token_service: JwtTokenService,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    claims = jwt_token_service.build_access_token_claims(
        subject_id=uuid4(),
        role=UserRole.ADMIN.value,
    )

    class FakeSession:
        pass

    monkeypatch.setattr(
        "modules.auth.presentation.dependencies.authentication.build_user_repository",
        lambda _session: FakeUserRepository([]),
    )

    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(
            claims=claims,
            session=cast(AsyncSession, FakeSession()),
        )

    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_rejects_inactive_user(
    jwt_token_service: JwtTokenService,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user = UserFactory.build(created_at=datetime.now(UTC))
    user.deactivate(at=datetime.now(UTC))
    claims = jwt_token_service.build_access_token_claims(
        subject_id=user.id,
        role=user.role.value,
    )

    class FakeSession:
        pass

    monkeypatch.setattr(
        "modules.auth.presentation.dependencies.authentication.build_user_repository",
        lambda _session: FakeUserRepository([user]),
    )

    with pytest.raises(InactiveUserError):
        await get_current_user(
            claims=claims,
            session=cast(AsyncSession, FakeSession()),
        )
