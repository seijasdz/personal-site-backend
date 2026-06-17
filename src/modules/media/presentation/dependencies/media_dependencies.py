from typing import Annotated

from fastapi import Depends

from infra.bootstrap.media import (
    build_archive_media_use_case,
    build_get_media_use_case,
    build_list_media_assets_use_case,
    build_publish_media_use_case,
    build_upload_media_use_case,
    ensure_storage_provider_initialized,
)
from infra.storage.minio_storage_provider import MinioStorageProvider
from modules.media.application.use_cases.get_media_use_case import GetMediaUseCase
from modules.media.application.use_cases.list_media_assets_use_case import (
    ListMediaAssetsUseCase,
)
from modules.media.application.use_cases.media_lifecycle_use_cases import (
    ArchiveMediaUseCase,
    PublishMediaUseCase,
)
from modules.media.application.use_cases.upload_media_use_case import UploadMediaUseCase


async def get_upload_media_use_case(
    _storage_provider: Annotated[
        MinioStorageProvider,
        Depends(ensure_storage_provider_initialized),
    ],
) -> UploadMediaUseCase:
    return build_upload_media_use_case()


async def get_get_media_use_case(
    _storage_provider: Annotated[
        MinioStorageProvider,
        Depends(ensure_storage_provider_initialized),
    ],
) -> GetMediaUseCase:
    return build_get_media_use_case()


async def get_list_media_assets_use_case() -> ListMediaAssetsUseCase:
    return build_list_media_assets_use_case()


def get_publish_media_use_case() -> PublishMediaUseCase:
    return build_publish_media_use_case()


def get_archive_media_use_case() -> ArchiveMediaUseCase:
    return build_archive_media_use_case()
