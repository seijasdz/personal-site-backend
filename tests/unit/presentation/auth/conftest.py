from datetime import UTC, datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from tests.helpers.settings import make_test_settings

from core.security import Ed25519KeyLoader, JwtTokenService
from modules.auth.application.commands.login_command import LoginCommand
from modules.auth.application.commands.logout_command import LogoutCommand
from modules.auth.application.commands.refresh_session_command import (
    RefreshSessionCommand,
)
from modules.auth.application.dto.login_result import LoginResult
from modules.auth.application.dto.refresh_session_result import RefreshSessionResult
from modules.auth.presentation.exception_handlers import (
    register_auth_exception_handlers,
)
from modules.auth.presentation.routers.auth_router import (
    router,
)


class FixedClock:
    def __init__(self, fixed_time: datetime) -> None:
        self._fixed_time = fixed_time

    def now(self) -> datetime:
        return self._fixed_time


class FakeLoginUseCase:
    async def execute(self, command: LoginCommand) -> LoginResult:
        raise NotImplementedError


class FakeLogoutUseCase:
    async def execute(self, command: LogoutCommand) -> None:
        raise NotImplementedError


class FakeRefreshSessionUseCase:
    async def execute(self, command: RefreshSessionCommand) -> RefreshSessionResult:
        raise NotImplementedError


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


@pytest.fixture
def auth_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    app.include_router(router, prefix="/api/v1")
    return app


@pytest.fixture
def auth_client(auth_app: FastAPI) -> TestClient:
    return TestClient(auth_app)
