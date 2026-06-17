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
from modules.configuration.application.commands.configuration_commands import (
    UpdateHomeConfigCommand,
    UpdateSiteSettingsCommand,
)
from modules.configuration.application.dto.configuration_results import (
    HomeConfigResult,
    SiteSettingsResult,
)
from modules.configuration.application.exceptions.configuration_application_errors import (
    HomeConfigNotFoundError,
    SiteSettingsNotFoundError,
)
from modules.configuration.application.queries.configuration_queries import (
    GetHomeConfigQuery,
    GetSiteSettingsQuery,
)
from modules.configuration.presentation.dependencies.authorization import (
    require_configuration_access,
)
from modules.configuration.presentation.dependencies.configuration_dependencies import (
    get_get_home_config_use_case,
    get_get_site_settings_use_case,
    get_update_home_config_use_case,
    get_update_site_settings_use_case,
)
from modules.configuration.presentation.exception_handlers import (
    register_configuration_exception_handlers,
)
from modules.configuration.presentation.public.routers.public_configuration_router import (  # noqa: E501
    router as public_configuration_router,
)
from modules.configuration.presentation.routers.admin_configuration_router import (
    router,
)
from shared.value_objects.call_to_action import CallToAction
from shared.value_objects.seo_meta import SeoMeta


class FakeGetSiteSettingsUseCase:
    async def execute(self, query: GetSiteSettingsQuery) -> SiteSettingsResult:
        raise NotImplementedError


class FakeUpdateSiteSettingsUseCase:
    async def execute(self, command: UpdateSiteSettingsCommand) -> SiteSettingsResult:
        raise NotImplementedError


class FakeGetHomeConfigUseCase:
    async def execute(self, query: GetHomeConfigQuery) -> HomeConfigResult:
        raise NotImplementedError


class FakeUpdateHomeConfigUseCase:
    async def execute(self, command: UpdateHomeConfigCommand) -> HomeConfigResult:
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
def configuration_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    register_configuration_exception_handlers(app)
    app.include_router(router, prefix="/api/v1")
    app.include_router(public_configuration_router, prefix="/api/v1")
    return app


@pytest.fixture
def configuration_client(configuration_app: FastAPI) -> TestClient:
    return TestClient(configuration_app)


@pytest.fixture
def authenticated_configuration_app(
    configuration_app: FastAPI,
    current_user: CurrentUser,
) -> FastAPI:
    configuration_app.dependency_overrides[get_current_user] = lambda: current_user
    return configuration_app


@pytest.fixture
def authenticated_configuration_client(
    authenticated_configuration_app: FastAPI,
) -> TestClient:
    return TestClient(authenticated_configuration_app)
