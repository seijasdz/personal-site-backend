from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from tests.unit.auth.application.conftest import FakeSessionRepository

from infra.bootstrap.auth import get_db_session
from modules.auth.domain.enums.user_role import UserRole
from modules.auth.presentation.dependencies.authentication import get_current_user
from modules.auth.presentation.models.current_user import CurrentUser
from modules.auth.presentation.routers import auth_router as auth_router_module


class FakeAsyncSession:
    async def commit(self) -> None:
        return None

    async def rollback(self) -> None:
        return None


async def _fake_db_session():
    yield FakeAsyncSession()


@pytest.fixture
def current_user() -> CurrentUser:
    return CurrentUser(
        id=uuid4(),
        email="admin@example.com",
        display_name="Admin User",
        role=UserRole.ADMIN,
        is_active=True,
    )


def test_get_current_user_profile_returns_authenticated_user(
    auth_client: TestClient,
    auth_app: FastAPI,
    current_user: CurrentUser,
) -> None:
    auth_app.dependency_overrides[get_current_user] = lambda: current_user

    response = auth_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": str(current_user.id),
        "email": current_user.email,
        "display_name": current_user.display_name,
        "role": current_user.role.value,
        "is_active": True,
    }


def test_logout_revokes_owned_session(
    auth_client: TestClient,
    auth_app: FastAPI,
    current_user: CurrentUser,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from tests.unit.auth.conftest import SessionFactory

    session = SessionFactory.create(
        user_id=current_user.id,
        created_at=datetime.now(UTC),
    )
    session_repository = FakeSessionRepository([session])
    revoked_commands: list = []

    class TrackingLogoutUseCase:
        async def execute(self, command) -> None:
            revoked_commands.append(command)

    auth_app.dependency_overrides[get_current_user] = lambda: current_user
    auth_app.dependency_overrides[get_db_session] = _fake_db_session
    monkeypatch.setattr(
        auth_router_module,
        "build_session_repository",
        lambda _session: session_repository,
    )
    monkeypatch.setattr(
        auth_router_module,
        "build_logout_use_case",
        lambda _session: TrackingLogoutUseCase(),
    )

    response = auth_client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": "Bearer access-token"},
        json={"session_id": str(session.id)},
    )

    assert response.status_code == 204
    assert len(revoked_commands) == 1
    assert revoked_commands[0].session_id == session.id
    set_cookie = response.headers.get("set-cookie", "")
    assert "refresh_token=" in set_cookie
    assert "Max-Age=0" in set_cookie


def test_logout_returns_403_for_foreign_session(
    auth_client: TestClient,
    auth_app: FastAPI,
    current_user: CurrentUser,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from tests.unit.auth.conftest import SessionFactory

    foreign_session = SessionFactory.create(
        user_id=uuid4(),
        created_at=datetime.now(UTC),
    )
    session_repository = FakeSessionRepository([foreign_session])
    auth_app.dependency_overrides[get_current_user] = lambda: current_user
    auth_app.dependency_overrides[get_db_session] = _fake_db_session
    monkeypatch.setattr(
        auth_router_module,
        "build_session_repository",
        lambda _session: session_repository,
    )

    response = auth_client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": "Bearer access-token"},
        json={"session_id": str(foreign_session.id)},
    )

    assert response.status_code == 403
    assert response.json() == {
        "detail": "Session does not belong to the authenticated user.",
    }


def test_logout_is_idempotent_for_missing_session(
    auth_client: TestClient,
    auth_app: FastAPI,
    current_user: CurrentUser,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session_repository = FakeSessionRepository()
    auth_app.dependency_overrides[get_current_user] = lambda: current_user
    auth_app.dependency_overrides[get_db_session] = _fake_db_session
    monkeypatch.setattr(
        auth_router_module,
        "build_session_repository",
        lambda _session: session_repository,
    )

    response = auth_client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": "Bearer access-token"},
        json={"session_id": str(uuid4())},
    )

    assert response.status_code == 204
