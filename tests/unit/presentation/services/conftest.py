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
from modules.services.application.commands.service_commands import CreateServiceCommand
from modules.services.application.dto.service_results import ServiceResult
from modules.services.application.queries.service_queries import (
    GetServiceQuery,
    ListServicesQuery,
)
from modules.services.presentation.exception_handlers import (
    register_service_exception_handlers,
)
from modules.services.presentation.routers.admin_service_router import router


class FakeCreateServiceUseCase:
    async def execute(self, command: CreateServiceCommand) -> ServiceResult:
        raise NotImplementedError


class FakeGetServiceUseCase:
    async def execute(self, query: GetServiceQuery) -> ServiceResult:
        raise NotImplementedError


class FakeListServicesUseCase:
    async def execute(self, query: ListServicesQuery):
        raise NotImplementedError


class FakeUpdateServiceUseCase:
    async def execute(self, command):
        raise NotImplementedError


class FakeDeleteServiceUseCase:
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
def service_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    register_service_exception_handlers(app)
    app.include_router(router, prefix="/api/v1")
    return app


@pytest.fixture
def service_client(service_app: FastAPI) -> TestClient:
    return TestClient(service_app)


@pytest.fixture
def authenticated_service_app(
    service_app: FastAPI,
    current_user: CurrentUser,
) -> FastAPI:
    service_app.dependency_overrides[get_current_user] = lambda: current_user
    return service_app


@pytest.fixture
def authenticated_service_client(
    authenticated_service_app: FastAPI,
) -> TestClient:
    return TestClient(authenticated_service_app)
