from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from infra.bootstrap.media import ensure_storage_provider_initialized
from modules.auth.domain.enums.user_role import UserRole
from modules.auth.presentation.dependencies.authentication import get_current_user
from modules.auth.presentation.exception_handlers import (
    register_auth_exception_handlers,
)
from modules.auth.presentation.models.current_user import CurrentUser
from modules.media.application.commands.media_lifecycle_commands import (
    ArchiveMediaCommand,
    PublishMediaCommand,
)
from modules.media.application.commands.upload_media_command import UploadMediaCommand
from modules.media.application.dto.get_media_result import GetMediaResult
from modules.media.application.dto.media_asset_list_results import MediaAssetListResult
from modules.media.application.dto.media_asset_result import MediaAssetResult
from modules.media.application.dto.upload_media_result import UploadMediaResult
from modules.media.application.queries.get_media_query import GetMediaQuery
from modules.media.application.queries.list_media_assets_query import (
    ListMediaAssetsQuery,
)
from modules.media.presentation.exception_handlers import (
    register_media_exception_handlers,
)
from modules.media.presentation.public.routers.public_media_router import (
    router as public_media_router,
)
from modules.media.presentation.routers.admin_media_router import router


class FakeUploadMediaUseCase:
    async def execute(self, command: UploadMediaCommand) -> UploadMediaResult:
        raise NotImplementedError


class FakeGetMediaUseCase:
    async def execute(self, query: GetMediaQuery) -> GetMediaResult:
        raise NotImplementedError


class FakeListMediaAssetsUseCase:
    async def execute(self, query: ListMediaAssetsQuery) -> MediaAssetListResult:
        raise NotImplementedError


class FakePublishMediaUseCase:
    async def execute(self, command: PublishMediaCommand) -> MediaAssetResult:
        raise NotImplementedError


class FakeArchiveMediaUseCase:
    async def execute(self, command: ArchiveMediaCommand) -> MediaAssetResult:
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
def media_app() -> FastAPI:
    app = FastAPI()
    register_auth_exception_handlers(app)
    register_media_exception_handlers(app)
    app.include_router(router, prefix="/api/v1")
    app.include_router(public_media_router, prefix="/api/v1")
    return app


@pytest.fixture
def media_client(media_app: FastAPI) -> TestClient:
    return TestClient(media_app)


@pytest.fixture
def authenticated_media_app(media_app: FastAPI, current_user: CurrentUser) -> FastAPI:
    async def noop_storage_init():
        return None

    media_app.dependency_overrides[get_current_user] = lambda: current_user
    media_app.dependency_overrides[ensure_storage_provider_initialized] = (
        noop_storage_init
    )
    return media_app


@pytest.fixture
def authenticated_media_client(authenticated_media_app: FastAPI) -> TestClient:
    return TestClient(authenticated_media_app)
