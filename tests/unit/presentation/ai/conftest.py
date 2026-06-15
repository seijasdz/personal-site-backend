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
from modules.ai.application.commands.ai_showcase_entry_commands import (
    CreateAiShowcaseEntryCommand,
)
from modules.ai.application.dto.ai_showcase_entry_results import (
    AiShowcaseEntryResult,
)
from modules.ai.application.queries.ai_showcase_entry_queries import (
    GetAiShowcaseEntryQuery,
    ListAiShowcaseEntriesQuery,
)
from modules.ai.presentation.exception_handlers import (
    register_ai_showcase_exception_handlers,
)
from modules.ai.presentation.routers.admin_ai_showcase_router import (
    router as ai_showcase_router,
)


class FakeCreateAiShowcaseEntryUseCase:
    async def execute(self, command: CreateAiShowcaseEntryCommand) -> AiShowcaseEntryResult:
        raise NotImplementedError


class FakeGetAiShowcaseEntryUseCase:
    async def execute(self, query: GetAiShowcaseEntryQuery) -> AiShowcaseEntryResult:
        raise NotImplementedError


class FakeListAiShowcaseEntriesUseCase:
    async def execute(self, query: ListAiShowcaseEntriesQuery):
        raise NotImplementedError


class FakeUpdateAiShowcaseEntryUseCase:
    async def execute(self, command) -> AiShowcaseEntryResult:
        raise NotImplementedError


class FakeDeleteAiShowcaseEntryUseCase:
    async def execute(self, command) -> None:
        raise NotImplementedError


class FakePublishAiShowcaseEntryUseCase:
    async def execute(self, command) -> AiShowcaseEntryResult:
        raise NotImplementedError


class FakeArchiveAiShowcaseEntryUseCase:
    async def execute(self, command) -> AiShowcaseEntryResult:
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
def ai_showcase_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    register_ai_showcase_exception_handlers(app)
    app.include_router(ai_showcase_router, prefix="/api/v1")
    return app


@pytest.fixture
def ai_showcase_client(ai_showcase_app: FastAPI) -> TestClient:
    return TestClient(ai_showcase_app)


@pytest.fixture
def authenticated_ai_showcase_app(
    ai_showcase_app: FastAPI,
    current_user: CurrentUser,
) -> FastAPI:
    ai_showcase_app.dependency_overrides[get_current_user] = lambda: current_user
    return ai_showcase_app


@pytest.fixture
def authenticated_ai_showcase_client(
    authenticated_ai_showcase_app: FastAPI,
) -> TestClient:
    return TestClient(authenticated_ai_showcase_app)
