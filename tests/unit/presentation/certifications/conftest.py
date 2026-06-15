from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from modules.auth.domain.enums.user_role import UserRole
from modules.auth.presentation.dependencies.authentication import get_current_user
from modules.auth.presentation.exception_handlers import (
    register_auth_exception_handlers,
)
from modules.auth.presentation.models.current_user import CurrentUser
from modules.certifications.application.commands.certification_commands import (
    CreateCertificationCommand,
)
from modules.certifications.application.dto.certification_results import (
    CertificationResult,
)
from modules.certifications.application.queries.certification_queries import (
    GetCertificationQuery,
    ListCertificationsQuery,
)
from modules.certifications.presentation.exception_handlers import (
    register_certification_exception_handlers,
)
from modules.certifications.presentation.routers.admin_certification_router import (
    router,
)


class FakeCreateCertificationUseCase:
    async def execute(self, command: CreateCertificationCommand) -> CertificationResult:
        raise NotImplementedError


class FakeGetCertificationUseCase:
    async def execute(self, query: GetCertificationQuery) -> CertificationResult:
        raise NotImplementedError


class FakeListCertificationsUseCase:
    async def execute(self, query: ListCertificationsQuery):
        raise NotImplementedError


class FakeDeleteCertificationUseCase:
    async def execute(self, command) -> None:
        raise NotImplementedError


@pytest.fixture
def current_user() -> CurrentUser:
    return CurrentUser(
        id=uuid4(),
        email="editor@example.com",
        display_name="Editor User",
        role=UserRole.EDITOR,
        is_active=True,
    )


@pytest.fixture
def certification_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    register_certification_exception_handlers(app)
    app.include_router(router, prefix="/api/v1")
    return app


@pytest.fixture
def certification_client(certification_app: FastAPI) -> TestClient:
    return TestClient(certification_app)


@pytest.fixture
def authenticated_certification_app(
    certification_app: FastAPI,
    current_user: CurrentUser,
) -> FastAPI:
    certification_app.dependency_overrides[get_current_user] = lambda: current_user
    return certification_app


@pytest.fixture
def authenticated_certification_client(
    authenticated_certification_app: FastAPI,
) -> TestClient:
    return TestClient(authenticated_certification_app)
