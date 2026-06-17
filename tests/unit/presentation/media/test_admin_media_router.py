from datetime import UTC, datetime

from tests.unit.presentation.media.conftest import (
    FakeArchiveMediaUseCase,
    FakeGetMediaUseCase,
    FakeListMediaAssetsUseCase,
    FakePublishMediaUseCase,
    FakeUploadMediaUseCase,
)

from core.storage.storage_object import StorageObject
from core.uuid7 import uuid7
from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.media.application.commands.upload_media_command import UploadMediaCommand
from modules.media.application.dto.get_media_result import GetMediaResult
from modules.media.application.dto.media_asset_list_results import (
    MediaAssetListItemResult,
    MediaAssetListResult,
)
from modules.media.application.dto.media_asset_result import MediaAssetResult
from modules.media.application.dto.upload_media_result import UploadMediaResult
from modules.media.application.exceptions.media_application_errors import (
    DuplicateMediaError,
    InvalidMediaOperationError,
    MediaNotFoundError,
)
from modules.media.application.queries.get_media_query import GetMediaQuery
from modules.media.application.queries.list_media_assets_query import (
    ListMediaAssetsQuery,
)
from modules.media.presentation.dependencies.authorization import require_media_access
from modules.media.presentation.dependencies.media_dependencies import (
    get_archive_media_use_case,
    get_get_media_use_case,
    get_list_media_assets_use_case,
    get_publish_media_use_case,
    get_upload_media_use_case,
)
from shared.domain.enums.publication_status import PublicationStatus


def test_admin_media_routes_are_registered(authenticated_media_client) -> None:
    paths = authenticated_media_client.app.openapi()["paths"]

    assert "/api/v1/admin/media" in paths
    assert "get" in paths["/api/v1/admin/media"]
    assert "post" in paths["/api/v1/admin/media"]
    assert "/api/v1/admin/media/{media_id}" in paths
    assert "/api/v1/admin/media/{media_id}/publish" in paths
    assert "/api/v1/admin/media/{media_id}/archive" in paths


def test_list_media_assets_returns_paginated_response(
    authenticated_media_app,
    authenticated_media_client,
) -> None:
    media_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeListMediaAssetsUseCase()

    async def execute(query: ListMediaAssetsQuery) -> MediaAssetListResult:
        assert query.page == 1
        assert query.page_size == 20
        return MediaAssetListResult(
            items=[
                MediaAssetListItemResult(
                    media_id=media_id,
                    filename="photo.png",
                    mime_type="image/png",
                    size=1024,
                    width=800,
                    height=600,
                    alt_text="Photo",
                    publication_status=PublicationStatus.DRAFT,
                    created_at=created_at,
                )
            ],
            page=1,
            page_size=20,
            total=1,
            pages=1,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_media_app.dependency_overrides[get_list_media_assets_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_media_client.get(
        "/api/v1/admin/media",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "items": [
            {
                "media_id": str(media_id),
                "filename": "photo.png",
                "mime_type": "image/png",
                "size": 1024,
                "width": 800,
                "height": 600,
                "alt_text": "Photo",
                "publication_status": "draft",
                "created_at": created_at.isoformat().replace("+00:00", "Z"),
            }
        ],
        "page": 1,
        "page_size": 20,
        "total": 1,
        "pages": 1,
    }


def test_list_media_assets_returns_401_when_unauthenticated(media_client) -> None:
    response = media_client.get("/api/v1/admin/media")

    assert response.status_code == 401


def test_list_media_assets_returns_403_for_unauthorized_role(
    authenticated_media_app,
    authenticated_media_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError(
            "Role 'editor' is not authorized for media operations."
        )

    authenticated_media_app.dependency_overrides[require_media_access] = deny_access

    response = authenticated_media_client.get(
        "/api/v1/admin/media",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_upload_media_returns_created_response(
    authenticated_media_app,
    authenticated_media_client,
    current_user,
) -> None:
    media_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeUploadMediaUseCase()

    async def execute(command: UploadMediaCommand) -> UploadMediaResult:
        assert command.content == b"upload-content"
        assert command.filename == "photo.png"
        assert command.mime_type == "image/png"
        return UploadMediaResult(
            media_id=media_id,
            storage_path=f"media/{media_id}/photo.png",
            filename="photo.png",
            mime_type="image/png",
            size=len(command.content),
            checksum="checksum-value",
            created_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_media_app.dependency_overrides[get_upload_media_use_case] = lambda: (
        fake_use_case
    )

    response = authenticated_media_client.post(
        "/api/v1/admin/media",
        files={"file": ("photo.png", b"upload-content", "image/png")},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201
    assert response.json() == {
        "media_id": str(media_id),
        "storage_path": f"media/{media_id}/photo.png",
        "filename": "photo.png",
        "mime_type": "image/png",
        "size": len(b"upload-content"),
        "checksum": "checksum-value",
        "created_at": created_at.isoformat().replace("+00:00", "Z"),
    }


def test_upload_media_returns_422_for_empty_file(
    authenticated_media_client,
) -> None:
    response = authenticated_media_client.post(
        "/api/v1/admin/media",
        files={"file": ("photo.png", b"", "image/png")},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Upload file must not be empty."


def test_upload_media_returns_422_for_invalid_metadata(
    authenticated_media_client,
) -> None:
    response = authenticated_media_client.post(
        "/api/v1/admin/media",
        files={"file": ("photo.png", b"upload-content", "image/png")},
        data={"metadata": "not-json"},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_upload_media_returns_422_for_non_object_metadata(
    authenticated_media_client,
) -> None:
    response = authenticated_media_client.post(
        "/api/v1/admin/media",
        files={"file": ("photo.png", b"upload-content", "image/png")},
        data={"metadata": '["value"]'},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_upload_media_accepts_valid_metadata_json(
    authenticated_media_app,
    authenticated_media_client,
) -> None:
    media_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    fake_use_case = FakeUploadMediaUseCase()

    async def execute(command: UploadMediaCommand) -> UploadMediaResult:
        assert command.metadata == {"source": "admin"}
        return UploadMediaResult(
            media_id=media_id,
            storage_path=f"media/{media_id}/photo.png",
            filename="photo.png",
            mime_type="image/png",
            size=len(command.content),
            checksum="checksum-value",
            created_at=created_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_media_app.dependency_overrides[get_upload_media_use_case] = lambda: (
        fake_use_case
    )

    response = authenticated_media_client.post(
        "/api/v1/admin/media",
        files={"file": ("photo.png", b"upload-content", "image/png")},
        data={"metadata": '{"source": "admin"}'},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 201


def test_upload_media_returns_409_for_duplicate_media(
    authenticated_media_app,
    authenticated_media_client,
) -> None:
    fake_use_case = FakeUploadMediaUseCase()

    async def execute(_command: UploadMediaCommand) -> UploadMediaResult:
        raise DuplicateMediaError("Media asset with the same checksum already exists.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_media_app.dependency_overrides[get_upload_media_use_case] = lambda: (
        fake_use_case
    )

    response = authenticated_media_client.post(
        "/api/v1/admin/media",
        files={"file": ("photo.png", b"duplicate-content", "image/png")},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 409


def test_upload_media_returns_401_when_unauthenticated(media_client) -> None:
    response = media_client.post(
        "/api/v1/admin/media",
        files={"file": ("photo.png", b"upload-content", "image/png")},
    )

    assert response.status_code == 401


def test_upload_media_returns_403_for_unauthorized_role(
    authenticated_media_app,
    authenticated_media_client,
    current_user,
    monkeypatch,
) -> None:
    async def deny_access():
        raise InsufficientRoleError(
            "Role 'editor' is not authorized for media operations."
        )

    authenticated_media_app.dependency_overrides[require_media_access] = deny_access

    response = authenticated_media_client.post(
        "/api/v1/admin/media",
        files={"file": ("photo.png", b"upload-content", "image/png")},
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_get_media_streams_file_content(
    authenticated_media_app,
    authenticated_media_client,
) -> None:
    media_id = uuid7()
    fake_use_case = FakeGetMediaUseCase()

    async def stream_content():
        yield b"streamed-content"

    async def execute(query: GetMediaQuery) -> GetMediaResult:
        assert query.media_id == media_id
        return GetMediaResult(
            media_id=media_id,
            storage_path=f"media/{media_id}/photo.png",
            filename="photo.png",
            mime_type="image/png",
            size=len(b"streamed-content"),
            width=None,
            height=None,
            checksum="checksum-value",
            metadata={},
            alt_text=None,
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
            updated_at=datetime(2026, 1, 1, tzinfo=UTC),
            storage_object=StorageObject(
                content=stream_content(),
                content_type="image/png",
                content_length=len(b"streamed-content"),
            ),
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_media_app.dependency_overrides[get_get_media_use_case] = lambda: (
        fake_use_case
    )

    response = authenticated_media_client.get(
        f"/api/v1/admin/media/{media_id}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.content == b"streamed-content"
    assert response.headers["content-type"] == "image/png"
    assert 'inline; filename="photo.png"' in response.headers["content-disposition"]


def test_get_media_returns_404_when_not_found(
    authenticated_media_app,
    authenticated_media_client,
) -> None:
    fake_use_case = FakeGetMediaUseCase()

    async def execute(_query: GetMediaQuery) -> GetMediaResult:
        raise MediaNotFoundError("Media asset not found.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_media_app.dependency_overrides[get_get_media_use_case] = lambda: (
        fake_use_case
    )

    response = authenticated_media_client.get(
        f"/api/v1/admin/media/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 404


def test_get_media_returns_401_when_unauthenticated(media_client) -> None:
    response = media_client.get(f"/api/v1/admin/media/{uuid7()}")

    assert response.status_code == 401


def test_get_media_returns_403_for_unauthorized_role(
    authenticated_media_app,
    authenticated_media_client,
) -> None:
    async def deny_access():
        raise InsufficientRoleError(
            "Role 'editor' is not authorized for media operations."
        )

    authenticated_media_app.dependency_overrides[require_media_access] = deny_access

    response = authenticated_media_client.get(
        f"/api/v1/admin/media/{uuid7()}",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 403


def test_publish_media_returns_updated_response(
    authenticated_media_app,
    authenticated_media_client,
) -> None:
    media_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    updated_at = datetime(2026, 1, 2, tzinfo=UTC)
    fake_use_case = FakePublishMediaUseCase()

    async def execute(command):
        assert command.media_id == media_id
        return MediaAssetResult(
            media_id=media_id,
            filename="photo.png",
            mime_type="image/png",
            size=1024,
            width=800,
            height=600,
            alt_text="Photo",
            publication_status=PublicationStatus.PUBLISHED,
            created_at=created_at,
            updated_at=updated_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_media_app.dependency_overrides[get_publish_media_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_media_client.post(
        f"/api/v1/admin/media/{media_id}/publish",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["publication_status"] == "published"


def test_publish_media_returns_422_for_invalid_operation(
    authenticated_media_app,
    authenticated_media_client,
) -> None:
    fake_use_case = FakePublishMediaUseCase()

    async def execute(_command):
        raise InvalidMediaOperationError("Media asset is already published.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_media_app.dependency_overrides[get_publish_media_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_media_client.post(
        f"/api/v1/admin/media/{uuid7()}/publish",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 422


def test_archive_media_returns_updated_response(
    authenticated_media_app,
    authenticated_media_client,
) -> None:
    media_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    updated_at = datetime(2026, 1, 3, tzinfo=UTC)
    fake_use_case = FakeArchiveMediaUseCase()

    async def execute(command):
        assert command.media_id == media_id
        return MediaAssetResult(
            media_id=media_id,
            filename="photo.png",
            mime_type="image/png",
            size=1024,
            width=800,
            height=600,
            alt_text="Photo",
            publication_status=PublicationStatus.ARCHIVED,
            created_at=created_at,
            updated_at=updated_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    authenticated_media_app.dependency_overrides[get_archive_media_use_case] = (
        lambda: fake_use_case
    )

    response = authenticated_media_client.post(
        f"/api/v1/admin/media/{media_id}/archive",
        headers={"Authorization": "Bearer access-token"},
    )

    assert response.status_code == 200
    assert response.json()["publication_status"] == "archived"
