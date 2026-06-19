from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.certifications.application.use_cases.certification_query_use_cases import (
    GetCertificationUseCase,
    ListCertificationsUseCase,
)
from modules.certifications.application.use_cases.public_certification_use_cases import (
    ListPublicCertificationsUseCase,
)
from modules.certifications.application.use_cases.create_certification_use_case import (
    CreateCertificationUseCase,
    RepositoryFactory,
)
from modules.certifications.application.use_cases.delete_certification_use_case import (
    DeleteCertificationUseCase,
)
from modules.certifications.application.use_cases.update_certification_use_case import (
    UpdateCertificationUseCase,
)
from modules.certifications.domain.repositories.certification_repository import (
    CertificationRepository,
)
from modules.certifications.infrastructure.repositories.sqlalchemy_certification_repository import (  # noqa: E501
    SqlAlchemyCertificationRepository,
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


def build_certification_repository(session: AsyncSession) -> CertificationRepository:
    return SqlAlchemyCertificationRepository(session)


def _certification_repository_factory() -> RepositoryFactory:
    return cast(RepositoryFactory, build_certification_repository)


def build_create_certification_use_case() -> CreateCertificationUseCase:
    session_factory = get_session_factory()
    return CreateCertificationUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_certification_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
    )


def build_update_certification_use_case() -> UpdateCertificationUseCase:
    session_factory = get_session_factory()
    return UpdateCertificationUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_certification_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
    )


def build_delete_certification_use_case() -> DeleteCertificationUseCase:
    session_factory = get_session_factory()
    return DeleteCertificationUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_certification_repository_factory(),
    )


def build_get_certification_use_case() -> GetCertificationUseCase:
    session_factory = get_session_factory()
    return GetCertificationUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_certification_repository_factory(),
    )


def build_list_certifications_use_case() -> ListCertificationsUseCase:
    session_factory = get_session_factory()
    return ListCertificationsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_certification_repository_factory(),
    )


def build_public_certification_read_repository(session: AsyncSession):
    from modules.certifications.infrastructure.repositories.sqlalchemy_public_certification_read_repository import (  # noqa: E501
        SqlAlchemyPublicCertificationReadRepository,
    )

    return SqlAlchemyPublicCertificationReadRepository(session)


def _public_certification_read_repository_factory():
    from collections.abc import Callable
    from typing import cast

    from modules.certifications.domain.repositories.public_certification_read_repository import (  # noqa: E501
        PublicCertificationReadRepository,
    )

    return cast(
        Callable[[object], PublicCertificationReadRepository],
        build_public_certification_read_repository,
    )


def build_list_public_certifications_use_case() -> ListPublicCertificationsUseCase:
    session_factory = get_session_factory()
    return ListPublicCertificationsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_public_certification_read_repository_factory(),
    )
