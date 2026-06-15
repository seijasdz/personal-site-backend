import pytest
from tests.helpers.settings import make_test_settings

from core.storage.exceptions import ObjectNotFoundError
from infra.storage.minio_storage_provider import MinioStorageProvider


@pytest.mark.asyncio
async def test_put_object_rejects_empty_storage_path() -> None:
    provider = MinioStorageProvider(make_test_settings())

    with pytest.raises(ValueError, match="storage_path must not be empty"):
        await provider.put_object("", b"content", "text/plain")


@pytest.mark.asyncio
async def test_get_object_rejects_empty_storage_path() -> None:
    provider = MinioStorageProvider(make_test_settings())

    with pytest.raises(ValueError, match="storage_path must not be empty"):
        await provider.get_object("   ")


def test_object_not_found_error_includes_storage_path() -> None:
    error = ObjectNotFoundError("media/example.png")

    assert error.storage_path == "media/example.png"
    assert "media/example.png" in str(error)
