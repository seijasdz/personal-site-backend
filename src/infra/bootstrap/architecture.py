from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.bootstrap.media import get_event_dispatcher
from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.architecture.application.use_cases.architecture_entry_query_use_cases import (  # noqa: E501
    GetArchitectureEntryBySlugUseCase,
    GetArchitectureEntryUseCase,
    ListArchitectureEntriesUseCase,
)
from modules.architecture.application.use_cases.archive_architecture_entry_use_case import (  # noqa: E501
    ArchiveArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.create_architecture_entry_use_case import (  # noqa: E501
    CreateArchitectureEntryUseCase,
    RepositoryFactory,
)
from modules.architecture.application.use_cases.delete_architecture_entry_use_case import (  # noqa: E501
    DeleteArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.publish_architecture_entry_use_case import (  # noqa: E501
    PublishArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.update_architecture_entry_use_case import (  # noqa: E501
    UpdateArchitectureEntryUseCase,
)
from modules.architecture.domain.repositories.architecture_entry_repository import (
    ArchitectureEntryRepository,
)
from modules.architecture.infrastructure.repositories.sqlalchemy_architecture_entry_repository import (  # noqa: E501
    SqlAlchemyArchitectureEntryRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.media.infrastructure.providers.media_asset_existence_adapter import (
    MediaAssetExistenceAdapter,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)
from modules.technologies.infrastructure.providers.technology_existence_adapter import (
    TechnologyExistenceAdapter,
)


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return create_session_factory()


@lru_cache
def get_media_asset_existence_port() -> MediaAssetExistencePort:
    return MediaAssetExistenceAdapter(session_factory=get_session_factory())


@lru_cache
def get_technology_existence_port() -> TechnologyExistencePort:
    return TechnologyExistenceAdapter(session_factory=get_session_factory())


def build_architecture_entry_repository(
    session: AsyncSession,
) -> ArchitectureEntryRepository:
    return SqlAlchemyArchitectureEntryRepository(session)


def _architecture_entry_repository_factory() -> RepositoryFactory:
    return cast(RepositoryFactory, build_architecture_entry_repository)


def build_create_architecture_entry_use_case() -> CreateArchitectureEntryUseCase:
    session_factory = get_session_factory()
    return CreateArchitectureEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_architecture_entry_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
    )


def build_update_architecture_entry_use_case() -> UpdateArchitectureEntryUseCase:
    session_factory = get_session_factory()
    return UpdateArchitectureEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_architecture_entry_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
    )


def build_delete_architecture_entry_use_case() -> DeleteArchitectureEntryUseCase:
    session_factory = get_session_factory()
    return DeleteArchitectureEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_architecture_entry_repository_factory(),
    )


def build_publish_architecture_entry_use_case() -> PublishArchitectureEntryUseCase:
    session_factory = get_session_factory()
    return PublishArchitectureEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_architecture_entry_repository_factory(),
        event_dispatcher=get_event_dispatcher(),
    )


def build_archive_architecture_entry_use_case() -> ArchiveArchitectureEntryUseCase:
    session_factory = get_session_factory()
    return ArchiveArchitectureEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_architecture_entry_repository_factory(),
        event_dispatcher=get_event_dispatcher(),
    )


def build_get_architecture_entry_use_case() -> GetArchitectureEntryUseCase:
    session_factory = get_session_factory()
    return GetArchitectureEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_architecture_entry_repository_factory(),
    )


def build_get_architecture_entry_by_slug_use_case() -> (
    GetArchitectureEntryBySlugUseCase
):
    session_factory = get_session_factory()
    return GetArchitectureEntryBySlugUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_architecture_entry_repository_factory(),
    )


def build_list_architecture_entries_use_case() -> ListArchitectureEntriesUseCase:
    session_factory = get_session_factory()
    return ListArchitectureEntriesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_architecture_entry_repository_factory(),
    )
