import pytest
from pydantic import SecretStr
from tests.helpers.settings import make_test_settings
from tests.helpers.storage import read_storage_object

from core.storage.exceptions import ObjectNotFoundError, StorageOperationError
from infra.storage.minio_storage_provider import create_storage_provider


@pytest.mark.asyncio
async def test_put_and_get_object(storage_provider) -> None:
    content = b"hello storage"
    storage_path = "integration/hello.txt"

    await storage_provider.put_object(
        storage_path,
        content,
        "text/plain",
    )

    storage_object = await storage_provider.get_object(storage_path)
    retrieved = await read_storage_object(storage_object)

    assert retrieved == content
    assert storage_object.content_type == "text/plain"
    assert storage_object.content_length == len(content)


@pytest.mark.asyncio
async def test_delete_object_removes_stored_content(storage_provider) -> None:
    storage_path = "integration/delete-me.txt"

    await storage_provider.put_object(
        storage_path,
        b"temporary",
        "text/plain",
    )
    await storage_provider.delete_object(storage_path)

    assert await storage_provider.exists(storage_path) is False


@pytest.mark.asyncio
async def test_get_object_raises_not_found_for_missing_object(
    storage_provider,
) -> None:
    with pytest.raises(ObjectNotFoundError, match="missing-object.txt"):
        await storage_provider.get_object("integration/missing-object.txt")


@pytest.mark.asyncio
async def test_exists_returns_false_for_missing_object(storage_provider) -> None:
    exists = await storage_provider.exists("integration/not-created.txt")

    assert exists is False


@pytest.mark.asyncio
async def test_exists_returns_true_for_existing_object(storage_provider) -> None:
    storage_path = "integration/exists.txt"
    await storage_provider.put_object(storage_path, b"exists", "text/plain")

    assert await storage_provider.exists(storage_path) is True


@pytest.mark.asyncio
async def test_storage_operation_error_propagates(minio_settings) -> None:
    provider = create_storage_provider(
        make_test_settings(
            storage_endpoint=minio_settings.storage_endpoint,
            storage_bucket=minio_settings.storage_bucket,
            storage_access_key="invalid-access-key",
            storage_secret_key=SecretStr("invalid-secret-key"),
        )
    )

    with pytest.raises(StorageOperationError):
        await provider.put_object(
            "integration/auth-failure.txt",
            b"content",
            "text/plain",
        )
