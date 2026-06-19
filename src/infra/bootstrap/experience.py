from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.experience.application.use_cases.create_experience_entry_use_case import (
    CreateExperienceEntryUseCase,
    RepositoryFactory,
)
from modules.experience.application.use_cases.delete_experience_entry_use_case import (
    DeleteExperienceEntryUseCase,
)
from modules.experience.application.use_cases.experience_query_use_cases import (
    GetExperienceEntryUseCase,
    ListExperienceEntriesUseCase,
)
from modules.experience.application.use_cases.public_experience_use_cases import (
    ListPublicExperiencesUseCase,
)
from modules.experience.application.use_cases.update_experience_entry_use_case import (
    UpdateExperienceEntryUseCase,
)
from modules.experience.domain.repositories.experience_entry_repository import (
    ExperienceEntryRepository,
)
from modules.experience.infrastructure.repositories.sqlalchemy_experience_entry_repository import (  # noqa: E501
    SqlAlchemyExperienceEntryRepository,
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


def build_experience_entry_repository(
    session: AsyncSession,
) -> ExperienceEntryRepository:
    return SqlAlchemyExperienceEntryRepository(session)


def _experience_repository_factory() -> RepositoryFactory:
    return cast(RepositoryFactory, build_experience_entry_repository)


def build_create_experience_entry_use_case() -> CreateExperienceEntryUseCase:
    session_factory = get_session_factory()
    return CreateExperienceEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_experience_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
    )


def build_update_experience_entry_use_case() -> UpdateExperienceEntryUseCase:
    session_factory = get_session_factory()
    return UpdateExperienceEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_experience_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
    )


def build_delete_experience_entry_use_case() -> DeleteExperienceEntryUseCase:
    session_factory = get_session_factory()
    return DeleteExperienceEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_experience_repository_factory(),
    )


def build_get_experience_entry_use_case() -> GetExperienceEntryUseCase:
    session_factory = get_session_factory()
    return GetExperienceEntryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_experience_repository_factory(),
    )


def build_list_experience_entries_use_case() -> ListExperienceEntriesUseCase:
    session_factory = get_session_factory()
    return ListExperienceEntriesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_experience_repository_factory(),
    )


def build_public_experience_read_repository(session: AsyncSession):
    from modules.experience.infrastructure.repositories.sqlalchemy_public_experience_read_repository import (  # noqa: E501
        SqlAlchemyPublicExperienceReadRepository,
    )

    return SqlAlchemyPublicExperienceReadRepository(session)


def _public_experience_read_repository_factory():
    from collections.abc import Callable
    from typing import cast

    from modules.experience.domain.repositories.public_experience_read_repository import (  # noqa: E501
        PublicExperienceReadRepository,
    )

    return cast(
        Callable[[object], PublicExperienceReadRepository],
        build_public_experience_read_repository,
    )


def build_list_public_experiences_use_case() -> ListPublicExperiencesUseCase:
    session_factory = get_session_factory()
    return ListPublicExperiencesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_public_experience_read_repository_factory(),
    )
