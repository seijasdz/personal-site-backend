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
from modules.architecture.application.commands.architecture_entry_commands import (
    CreateArchitectureEntryCommand,
)
from modules.architecture.application.dto.architecture_entry_results import (
    ArchitectureEntryResult,
)
from modules.architecture.application.queries.architecture_entry_queries import (
    GetArchitectureEntryQuery,
    ListArchitectureEntriesQuery,
)
from modules.architecture.presentation.exception_handlers import (
    register_architecture_exception_handlers,
)
from modules.architecture.presentation.routers.admin_architecture_router import (
    router as architecture_router,
)


class FakeCreateArchitectureEntryUseCase:
    async def execute(self, command: CreateArchitectureEntryCommand) -> ArchitectureEntryResult:
        raise NotImplementedError


class FakeGetArchitectureEntryUseCase:
    async def execute(self, query: GetArchitectureEntryQuery) -> ArchitectureEntryResult:
        raise NotImplementedError


class FakeListArchitectureEntriesUseCase:
    async def execute(self, query: ListArchitectureEntriesQuery):
        raise NotImplementedError


class FakeUpdateArchitectureEntryUseCase:
    async def execute(self, command) -> ArchitectureEntryResult:
        raise NotImplementedError


class FakeDeleteArchitectureEntryUseCase:
    async def execute(self, command) -> None:
        raise NotImplementedError


class FakePublishArchitectureEntryUseCase:
    async def execute(self, command) -> ArchitectureEntryResult:
        raise NotImplementedError


class FakeArchiveArchitectureEntryUseCase:
    async def execute(self, command) -> ArchitectureEntryResult:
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
def architecture_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    register_architecture_exception_handlers(app)
    app.include_router(architecture_router, prefix="/api/v1")
    return app


@pytest.fixture
def architecture_client(architecture_app: FastAPI) -> TestClient:
    return TestClient(architecture_app)


@pytest.fixture
def authenticated_architecture_app(
    architecture_app: FastAPI,
    current_user: CurrentUser,
) -> FastAPI:
    architecture_app.dependency_overrides[get_current_user] = lambda: current_user
    return architecture_app


@pytest.fixture
def authenticated_architecture_client(
    authenticated_architecture_app: FastAPI,
) -> TestClient:
    return TestClient(authenticated_architecture_app)
