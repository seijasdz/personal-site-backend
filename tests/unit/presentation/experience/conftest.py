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
from modules.experience.application.commands.experience_commands import (
    CreateExperienceEntryCommand,
)
from modules.experience.application.dto.experience_results import ExperienceEntryResult
from modules.experience.application.dto.public_experience_results import (
    PublicExperienceListResult,
)
from modules.experience.application.queries.experience_queries import (
    GetExperienceEntryQuery,
    ListExperienceEntriesQuery,
)
from modules.experience.application.queries.public_experience_queries import (
    ListPublicExperiencesQuery,
)
from modules.experience.presentation.exception_handlers import (
    register_experience_exception_handlers,
)
from modules.experience.presentation.public.dependencies.public_experience_dependencies import (  # noqa: E501
    get_list_public_experiences_use_case,
)
from modules.experience.presentation.public.routers.public_experience_router import (
    router as public_experience_router,
)
from modules.experience.presentation.routers.admin_experience_router import router


class FakeCreateExperienceEntryUseCase:
    async def execute(
        self,
        command: CreateExperienceEntryCommand,
    ) -> ExperienceEntryResult:
        raise NotImplementedError


class FakeGetExperienceEntryUseCase:
    async def execute(self, query: GetExperienceEntryQuery) -> ExperienceEntryResult:
        raise NotImplementedError


class FakeListExperienceEntriesUseCase:
    async def execute(self, query: ListExperienceEntriesQuery):
        raise NotImplementedError


class FakeListPublicExperiencesUseCase:
    async def execute(
        self,
        query: ListPublicExperiencesQuery,
    ) -> PublicExperienceListResult:
        raise NotImplementedError


class FakeDeleteExperienceEntryUseCase:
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
def experience_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    register_experience_exception_handlers(app)
    app.include_router(router, prefix="/api/v1")
    return app


@pytest.fixture
def experience_client(experience_app: FastAPI) -> TestClient:
    return TestClient(experience_app)


@pytest.fixture
def authenticated_experience_app(
    experience_app: FastAPI,
    current_user: CurrentUser,
) -> FastAPI:
    experience_app.dependency_overrides[get_current_user] = lambda: current_user
    return experience_app


@pytest.fixture
def authenticated_experience_client(
    authenticated_experience_app: FastAPI,
) -> TestClient:
    return TestClient(authenticated_experience_app)


@pytest.fixture
def public_experience_app(experience_app: FastAPI) -> FastAPI:
    experience_app.include_router(public_experience_router, prefix="/api/v1")
    return experience_app


@pytest.fixture
def public_experience_client(public_experience_app: FastAPI) -> TestClient:
    return TestClient(public_experience_app)
