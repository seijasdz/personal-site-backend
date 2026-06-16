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
from modules.projects.application.dto.public_project_results import (
    PublicProjectListResult,
    PublicProjectResult,
)
from modules.projects.application.queries.public_project_queries import (
    GetPublicProjectBySlugQuery,
    GetPublicRelatedProjectsQuery,
    ListPublicProjectsQuery,
)
from modules.projects.application.use_cases.get_public_related_projects_use_case import (
    GetPublicRelatedProjectsUseCase,
)
from modules.projects.application.use_cases.public_project_use_cases import (
    GetPublicProjectBySlugUseCase,
    ListPublicProjectsUseCase,
)
from modules.projects.presentation.public.dependencies.public_project_dependencies import (  # noqa: E501
    get_get_public_project_by_slug_use_case,
    get_get_public_related_projects_use_case,
    get_list_public_projects_use_case,
)
from modules.projects.presentation.public.routers.public_project_router import (
    router as public_project_router,
)
from modules.projects.presentation.routers.admin_project_router import router
from modules.search.application.dto.discovery_results import RelatedContentListResult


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


class FakeListPublicProjectsUseCase:
    async def execute(self, query: ListPublicProjectsQuery) -> PublicProjectListResult:
        raise NotImplementedError


class FakeGetPublicProjectBySlugUseCase:
    async def execute(self, query: GetPublicProjectBySlugQuery) -> PublicProjectResult:
        raise NotImplementedError


class FakeGetPublicRelatedProjectsUseCase:
    async def execute(
        self,
        query: GetPublicRelatedProjectsQuery,
    ) -> RelatedContentListResult:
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


@pytest.fixture
def public_project_app(project_app: FastAPI) -> FastAPI:
    project_app.include_router(public_project_router, prefix="/api/v1")
    return project_app


@pytest.fixture
def public_project_client(public_project_app: FastAPI) -> TestClient:
    return TestClient(public_project_app)
