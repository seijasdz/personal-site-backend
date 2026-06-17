from datetime import UTC, datetime

from tests.unit.presentation.media.conftest import FakeGetMediaUseCase

from core.storage.storage_object import StorageObject
from core.uuid7 import uuid7
from modules.media.application.dto.get_media_result import GetMediaResult
from modules.media.application.exceptions.media_application_errors import (
    MediaNotFoundError,
)
from modules.media.application.queries.get_media_query import GetMediaQuery
from modules.media.application.use_cases.get_public_media_use_case import (
    GetPublicMediaUseCase,
)
from modules.media.presentation.public.dependencies.public_media_dependencies import (
    get_get_public_media_use_case,
)


def test_public_media_route_is_registered(media_client) -> None:
    paths = media_client.app.openapi()["paths"]

    assert "/api/v1/public/media/{media_id}" in paths
    assert "get" in paths["/api/v1/public/media/{media_id}"]


def test_get_public_media_streams_file_content(
    media_app,
    media_client,
) -> None:
    media_id = uuid7()
    fake_use_case = FakeGetMediaUseCase()

    async def stream_content():
        yield b"public-streamed-content"

    async def execute(query: GetMediaQuery) -> GetMediaResult:
        assert query.media_id == media_id
        return GetMediaResult(
            media_id=media_id,
            storage_path=f"media/{media_id}/photo.png",
            filename="photo.png",
            mime_type="image/png",
            size=len(b"public-streamed-content"),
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
                content_length=len(b"public-streamed-content"),
            ),
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    media_app.dependency_overrides[get_get_public_media_use_case] = (
        lambda: fake_use_case  # type: ignore[return-value]
    )

    response = media_client.get(f"/api/v1/public/media/{media_id}")

    assert response.status_code == 200
    assert response.content == b"public-streamed-content"
    assert response.headers["content-type"] == "image/png"
    assert 'inline; filename="photo.png"' in response.headers["content-disposition"]


def test_get_public_media_returns_404_when_not_found(
    media_app,
    media_client,
) -> None:
    fake_use_case = FakeGetMediaUseCase()

    async def execute(_query: GetMediaQuery) -> GetMediaResult:
        raise MediaNotFoundError("Media asset not found.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    media_app.dependency_overrides[get_get_public_media_use_case] = (
        lambda: fake_use_case
    )

    response = media_client.get(f"/api/v1/public/media/{uuid7()}")

    assert response.status_code == 404


def test_get_public_media_does_not_require_authentication(media_client) -> None:
    response = media_client.get(f"/api/v1/public/media/{uuid7()}")

    assert response.status_code != 401
