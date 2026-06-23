from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.media.infrastructure.providers.media_asset_existence_adapter import (
    MediaAssetExistenceAdapter,
)
from modules.technologies.application.use_cases.create_technology_use_case import (
    CreateTechnologyUseCase,
    RepositoryFactory,
)
from modules.technologies.application.use_cases.delete_technology_use_case import (
    DeleteTechnologyUseCase,
)
from modules.technologies.application.use_cases.public_technology_use_cases import (
    GetPublicTechnologyBySlugUseCase,
    ListPublicTechnologiesUseCase,
)
from modules.technologies.application.use_cases.technology_query_use_cases import (
    GetTechnologyUseCase,
    ListTechnologiesUseCase,
)
from modules.technologies.domain.repositories.public_technology_read_repository import (  # noqa: E501
    PublicTechnologyReadRepository,
)
from modules.technologies.infrastructure.repositories.sqlalchemy_public_technology_read_repository import (  # noqa: E501
    SqlAlchemyPublicTechnologyReadRepository,
)
from modules.technologies.application.use_cases.update_technology_use_case import (
    UpdateTechnologyUseCase,
)
from modules.technologies.domain.repositories.technology_repository import (
    TechnologyRepository,
)
from modules.technologies.infrastructure.repositories.sqlalchemy_technology_repository import (  # noqa: E501
    SqlAlchemyTechnologyRepository,
)


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return create_session_factory()


@lru_cache
def get_media_asset_existence_port() -> MediaAssetExistencePort:
    return MediaAssetExistenceAdapter(session_factory=get_session_factory())


def build_technology_repository(session: AsyncSession) -> TechnologyRepository:
    return SqlAlchemyTechnologyRepository(session)


def build_public_technology_read_repository(
    session: AsyncSession,
) -> PublicTechnologyReadRepository:
    return SqlAlchemyPublicTechnologyReadRepository(session)


def _public_technology_read_repository_factory():
    return cast(
        "Callable[[object], PublicTechnologyReadRepository]",
        build_public_technology_read_repository,
    )


def _technology_repository_factory() -> RepositoryFactory:
    return cast(RepositoryFactory, build_technology_repository)


def build_create_technology_use_case() -> CreateTechnologyUseCase:
    session_factory = get_session_factory()
    return CreateTechnologyUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_technology_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
    )


def build_update_technology_use_case() -> UpdateTechnologyUseCase:
    session_factory = get_session_factory()
    return UpdateTechnologyUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_technology_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
    )


def build_delete_technology_use_case() -> DeleteTechnologyUseCase:
    session_factory = get_session_factory()
    return DeleteTechnologyUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_technology_repository_factory(),
    )


def build_get_technology_use_case() -> GetTechnologyUseCase:
    session_factory = get_session_factory()
    return GetTechnologyUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_technology_repository_factory(),
    )


def build_list_technologies_use_case() -> ListTechnologiesUseCase:
    session_factory = get_session_factory()
    return ListTechnologiesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_technology_repository_factory(),
    )


def build_list_public_technologies_use_case() -> ListPublicTechnologiesUseCase:
    session_factory = get_session_factory()
    return ListPublicTechnologiesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_public_technology_read_repository_factory(),
    )


def build_get_public_technology_by_slug_use_case() -> GetPublicTechnologyBySlugUseCase:
    session_factory = get_session_factory()
    return GetPublicTechnologyBySlugUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_public_technology_read_repository_factory(),
    )
