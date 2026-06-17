from typing import Annotated

from fastapi import Depends

from infra.bootstrap.media import (
    build_get_public_media_use_case,
    ensure_storage_provider_initialized,
)
from infra.storage.minio_storage_provider import MinioStorageProvider
from modules.media.application.use_cases.get_public_media_use_case import (
    GetPublicMediaUseCase,
)


async def get_get_public_media_use_case(
    _storage_provider: Annotated[
        MinioStorageProvider,
        Depends(ensure_storage_provider_initialized),
    ],
) -> GetPublicMediaUseCase:
    return build_get_public_media_use_case()
