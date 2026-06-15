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
from modules.projects.application.commands.project_commands import CreateProjectCommand
from modules.projects.application.dto.project_results import ProjectResult
from modules.projects.application.queries.project_queries import (
    GetProjectQuery,
    ListProjectsQuery,
)
from modules.projects.presentation.exception_handlers import (
    register_project_exception_handlers,
)
from modules.projects.presentation.routers.admin_project_router import router


class FakeCreateProjectUseCase:
    async def execute(self, command: CreateProjectCommand) -> ProjectResult:
        raise NotImplementedError


class FakeGetProjectUseCase:
    async def execute(self, query: GetProjectQuery) -> ProjectResult:
        raise NotImplementedError


class FakeListProjectsUseCase:
    async def execute(self, query: ListProjectsQuery):
        raise NotImplementedError


class FakeUpdateProjectUseCase:
    async def execute(self, command):
        raise NotImplementedError


class FakeDeleteProjectUseCase:
    async def execute(self, command) -> None:
        raise NotImplementedError


class FakePublishProjectUseCase:
    async def execute(self, command) -> ProjectResult:
        raise NotImplementedError


class FakeArchiveProjectUseCase:
    async def execute(self, command) -> ProjectResult:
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
def project_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    register_project_exception_handlers(app)
    app.include_router(router, prefix="/api/v1")
    return app


@pytest.fixture
def project_client(project_app: FastAPI) -> TestClient:
    return TestClient(project_app)


@pytest.fixture
def authenticated_project_app(
    project_app: FastAPI,
    current_user: CurrentUser,
) -> FastAPI:
    project_app.dependency_overrides[get_current_user] = lambda: current_user
    return project_app


@pytest.fixture
def authenticated_project_client(
    authenticated_project_app: FastAPI,
) -> TestClient:
    return TestClient(authenticated_project_app)
