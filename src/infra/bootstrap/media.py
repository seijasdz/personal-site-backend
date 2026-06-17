from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession

from infra.bootstrap.auth import get_settings
from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from infra.events.in_process_event_dispatcher import InProcessEventDispatcher
from infra.storage.minio_storage_provider import (
    MinioStorageProvider,
    create_storage_provider,
)
from modules.media.application.use_cases.get_media_use_case import (
    GetMediaUseCase,
)
from modules.media.application.use_cases.get_media_use_case import (
    RepositoryFactory as GetMediaRepositoryFactory,
)
from modules.media.application.use_cases.get_public_media_use_case import (
    GetPublicMediaUseCase,
)
from modules.media.application.use_cases.get_public_media_use_case import (
    RepositoryFactory as GetPublicMediaRepositoryFactory,
)
from modules.media.application.use_cases.list_media_assets_use_case import (
    ListMediaAssetsUseCase,
)
from modules.media.application.use_cases.list_media_assets_use_case import (
    RepositoryFactory as ListMediaRepositoryFactory,
)
from modules.media.application.use_cases.media_lifecycle_use_cases import (
    ArchiveMediaUseCase,
    PublishMediaUseCase,
)
from modules.media.application.use_cases.media_lifecycle_use_cases import (
    RepositoryFactory as MediaLifecycleRepositoryFactory,
)
from modules.media.application.use_cases.upload_media_use_case import (
    RepositoryFactory as UploadMediaRepositoryFactory,
)
from modules.media.application.use_cases.upload_media_use_case import (
    UploadMediaUseCase,
)
from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)
from modules.media.domain.repositories.media_asset_repository import (
    MediaAssetRepository,
)
from modules.media.infrastructure.providers.media_publication_adapter import (
    MediaPublicationAdapter,
)
from modules.media.infrastructure.repositories.sqlalchemy_media_asset_repository import (  # noqa: E501
    SqlAlchemyMediaAssetRepository,
)

_storage_initialized = False


@lru_cache
def get_storage_provider() -> MinioStorageProvider:
    return create_storage_provider(get_settings())


async def ensure_storage_provider_initialized() -> MinioStorageProvider:
    global _storage_initialized
    provider = get_storage_provider()
    if not _storage_initialized:
        await provider.initialize()
        _storage_initialized = True
    return provider


@lru_cache
def get_event_dispatcher() -> InProcessEventDispatcher:
    return InProcessEventDispatcher()


@lru_cache
def get_media_publication_port() -> MediaPublicationPort:
    return MediaPublicationAdapter()


def build_media_repository(session: AsyncSession) -> MediaAssetRepository:
    return SqlAlchemyMediaAssetRepository(session)


def _media_repository_factory() -> UploadMediaRepositoryFactory:
    return cast(UploadMediaRepositoryFactory, build_media_repository)


def build_upload_media_use_case() -> UploadMediaUseCase:
    session_factory = create_session_factory()

    return UploadMediaUseCase(
        storage_port=get_storage_provider(),
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        event_dispatcher=get_event_dispatcher(),
        repository_factory=_media_repository_factory(),
    )


def build_get_media_use_case() -> GetMediaUseCase:
    session_factory = create_session_factory()

    return GetMediaUseCase(
        storage_port=get_storage_provider(),
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=cast(GetMediaRepositoryFactory, build_media_repository),
    )


def build_get_public_media_use_case() -> GetPublicMediaUseCase:
    session_factory = create_session_factory()

    return GetPublicMediaUseCase(
        storage_port=get_storage_provider(),
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=cast(
            GetPublicMediaRepositoryFactory,
            build_media_repository,
        ),
    )


def build_publish_media_use_case() -> PublishMediaUseCase:
    session_factory = create_session_factory()

    return PublishMediaUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=cast(
            MediaLifecycleRepositoryFactory,
            build_media_repository,
        ),
    )


def build_archive_media_use_case() -> ArchiveMediaUseCase:
    session_factory = create_session_factory()

    return ArchiveMediaUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=cast(
            MediaLifecycleRepositoryFactory,
            build_media_repository,
        ),
    )


def build_list_media_assets_use_case() -> ListMediaAssetsUseCase:
    session_factory = create_session_factory()

    return ListMediaAssetsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=cast(ListMediaRepositoryFactory, build_media_repository),
    )
