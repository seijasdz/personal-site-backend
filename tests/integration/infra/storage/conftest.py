from collections.abc import AsyncIterator, Iterator

import pytest
from pydantic import SecretStr
from testcontainers.minio import MinioContainer
from tests.helpers.settings import make_test_settings

from core.config import Settings
from infra.storage.minio_storage_provider import (
    MinioStorageProvider,
    create_storage_provider,
)


@pytest.fixture(scope="session")
def minio_settings() -> Iterator[Settings]:
    with MinioContainer() as minio:
        config = minio.get_config()
        yield make_test_settings(
            storage_endpoint=f"http://{config['endpoint']}",
            storage_bucket="test-bucket",
            storage_access_key=config["access_key"],
            storage_secret_key=SecretStr(config["secret_key"]),
        )


@pytest.fixture
async def storage_provider(
    minio_settings: Settings,
) -> AsyncIterator[MinioStorageProvider]:
    provider = create_storage_provider(minio_settings)
    await provider.initialize()
    yield provider
