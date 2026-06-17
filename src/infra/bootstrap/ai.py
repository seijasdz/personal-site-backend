from collections.abc import Callable
from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.bootstrap.media import get_event_dispatcher, get_media_publication_port
from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.ai.application.use_cases.ai_showcase_entry_query_use_cases import (  # noqa: E501
    GetAiShowcaseEntryBySlugUseCase,
    GetAiShowcaseEntryUseCase,
    ListAiShowcaseEntriesUseCase,
)
from modules.ai.application.use_cases.archive_ai_showcase_entry_use_case import (  # noqa: E501
    ArchiveAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.create_ai_showcase_entry_use_case import (  # noqa: E501
    CreateAiShowcaseEntryUseCase,
    RepositoryFactory,
)
from modules.ai.application.use_cases.delete_ai_showcase_entry_use_case import (  # noqa: E501
    DeleteAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.publish_ai_showcase_entry_use_case import (  # noqa: E501
    PublishAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.update_ai_showcase_entry_use_case import (  # noqa: E501
    UpdateAiShowcaseEntryUseCase,
)
from modules.ai.domain.repositories.ai_showcase_entry_repository import (
    AiShowcaseEntryRepository,
)
from modules.ai.infrastructure.repositories.sqlalchemy_ai_showcase_entry_repository import (  # noqa: E501
    SqlAlchemyAiShowcaseEntryRepository,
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


def build_ai_showcase_entry_repository(
    session: AsyncSession,
) -> AiShowcaseEntryRepository:
    return SqlAlchemyAiShowcaseEntryRepository(session)


def _ai_showcase_entry_repository_factory() -> RepositoryFactory:
    return cast(RepositoryFactory, build_ai_showcase_entry_repository)


def build_create_ai_showcase_entry_use_case() -> CreateAiShowcaseEntryUseCase:
    session_factory = get_session_factory()
    return CreateAiShowcaseEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_ai_showcase_entry_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
    )


def build_update_ai_showcase_entry_use_case() -> UpdateAiShowcaseEntryUseCase:
    session_factory = get_session_factory()
    return UpdateAiShowcaseEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_ai_showcase_entry_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
        media_publication_port=get_media_publication_port(),
    )


def build_delete_ai_showcase_entry_use_case() -> DeleteAiShowcaseEntryUseCase:
    session_factory = get_session_factory()
    return DeleteAiShowcaseEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_ai_showcase_entry_repository_factory(),
    )


def build_publish_ai_showcase_entry_use_case() -> PublishAiShowcaseEntryUseCase:
    session_factory = get_session_factory()
    return PublishAiShowcaseEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_ai_showcase_entry_repository_factory(),
        event_dispatcher=get_event_dispatcher(),
        media_publication_port=get_media_publication_port(),
    )


def build_archive_ai_showcase_entry_use_case() -> ArchiveAiShowcaseEntryUseCase:
    session_factory = get_session_factory()
    return ArchiveAiShowcaseEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_ai_showcase_entry_repository_factory(),
        event_dispatcher=get_event_dispatcher(),
    )


def build_get_ai_showcase_entry_use_case() -> GetAiShowcaseEntryUseCase:
    session_factory = get_session_factory()
    return GetAiShowcaseEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_ai_showcase_entry_repository_factory(),
    )


def build_get_ai_showcase_entry_by_slug_use_case() -> (
    GetAiShowcaseEntryBySlugUseCase
):
    session_factory = get_session_factory()
    return GetAiShowcaseEntryBySlugUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_ai_showcase_entry_repository_factory(),
    )


def build_list_ai_showcase_entries_use_case() -> ListAiShowcaseEntriesUseCase:
    session_factory = get_session_factory()
    return ListAiShowcaseEntriesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_ai_showcase_entry_repository_factory(),
    )


def build_public_ai_showcase_entry_read_repository(session: AsyncSession):
    from modules.ai.infrastructure.repositories.sqlalchemy_public_ai_showcase_entry_read_repository import (  # noqa: E501
        SqlAlchemyPublicAiShowcaseEntryReadRepository,
    )

    return SqlAlchemyPublicAiShowcaseEntryReadRepository(session)


def _public_ai_showcase_entry_read_repository_factory():
    from modules.ai.domain.repositories.public_ai_showcase_entry_read_repository import (  # noqa: E501
        PublicAiShowcaseEntryReadRepository,
    )

    return cast(
        Callable[[object], PublicAiShowcaseEntryReadRepository],
        build_public_ai_showcase_entry_read_repository,
    )


def build_list_public_ai_showcase_entries_use_case():
    from modules.ai.application.use_cases.public_ai_showcase_entry_use_cases import (
        ListPublicAiShowcaseEntriesUseCase,
    )

    session_factory = get_session_factory()
    return ListPublicAiShowcaseEntriesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_public_ai_showcase_entry_read_repository_factory(),
    )


def build_get_public_ai_showcase_entry_by_slug_use_case():
    from modules.ai.application.use_cases.public_ai_showcase_entry_use_cases import (
        GetPublicAiShowcaseEntryBySlugUseCase,
    )

    session_factory = get_session_factory()
    return GetPublicAiShowcaseEntryBySlugUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_public_ai_showcase_entry_read_repository_factory(),
    )


def build_get_public_related_ai_showcase_entries_use_case():
    from infra.bootstrap.search import build_get_related_ai_showcase_entries_use_case
    from modules.ai.application.use_cases.get_public_related_ai_showcase_entries_use_case import (  # noqa: E501
        GetPublicRelatedAiShowcaseEntriesUseCase,
    )

    return GetPublicRelatedAiShowcaseEntriesUseCase(
        get_public_entry_by_slug_use_case=build_get_public_ai_showcase_entry_by_slug_use_case(),
        get_related_entries_use_case=build_get_related_ai_showcase_entries_use_case(),
    )
