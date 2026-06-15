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
from modules.technologies.application.commands.technology_commands import (
    CreateTechnologyCommand,
)
from modules.technologies.application.dto.technology_results import TechnologyResult
from modules.technologies.application.queries.technology_queries import (
    GetTechnologyQuery,
    ListTechnologiesQuery,
)
from modules.technologies.presentation.exception_handlers import (
    register_technology_exception_handlers,
)
from modules.technologies.presentation.routers.admin_technology_router import router


class FakeCreateTechnologyUseCase:
    async def execute(self, command: CreateTechnologyCommand) -> TechnologyResult:
        raise NotImplementedError


class FakeGetTechnologyUseCase:
    async def execute(self, query: GetTechnologyQuery) -> TechnologyResult:
        raise NotImplementedError


class FakeListTechnologiesUseCase:
    async def execute(self, query: ListTechnologiesQuery):
        raise NotImplementedError


class FakeUpdateTechnologyUseCase:
    async def execute(self, command):
        raise NotImplementedError


class FakeDeleteTechnologyUseCase:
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
def technology_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    register_technology_exception_handlers(app)
    app.include_router(router, prefix="/api/v1")
    return app


@pytest.fixture
def technology_client(technology_app: FastAPI) -> TestClient:
    return TestClient(technology_app)


@pytest.fixture
def authenticated_technology_app(
    technology_app: FastAPI,
    current_user: CurrentUser,
) -> FastAPI:
    technology_app.dependency_overrides[get_current_user] = lambda: current_user
    return technology_app


@pytest.fixture
def authenticated_technology_client(
    authenticated_technology_app: FastAPI,
) -> TestClient:
    return TestClient(authenticated_technology_app)
