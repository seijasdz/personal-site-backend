from collections.abc import Callable
from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.bootstrap.media import get_event_dispatcher, get_media_publication_port
from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.media.infrastructure.providers.media_asset_existence_adapter import (
    MediaAssetExistenceAdapter,
)
from modules.projects.application.use_cases.archive_project_use_case import (
    ArchiveProjectUseCase,
)
from modules.projects.application.use_cases.create_project_use_case import (
    CreateProjectUseCase,
    RepositoryFactory,
)
from modules.projects.application.use_cases.delete_project_use_case import (
    DeleteProjectUseCase,
)
from modules.projects.application.use_cases.project_query_use_cases import (
    GetProjectUseCase,
    ListProjectsUseCase,
)
from modules.projects.application.use_cases.publish_project_use_case import (
    PublishProjectUseCase,
)
from modules.projects.application.use_cases.update_project_use_case import (
    UpdateProjectUseCase,
)
from modules.projects.domain.repositories.project_repository import ProjectRepository
from modules.projects.infrastructure.repositories.sqlalchemy_project_repository import (  # noqa: E501
    SqlAlchemyProjectRepository,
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


def build_project_repository(session: AsyncSession) -> ProjectRepository:
    return SqlAlchemyProjectRepository(session)


def _project_repository_factory() -> RepositoryFactory:
    return cast(RepositoryFactory, build_project_repository)


def build_create_project_use_case() -> CreateProjectUseCase:
    session_factory = get_session_factory()
    return CreateProjectUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_project_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
    )


def build_update_project_use_case() -> UpdateProjectUseCase:
    session_factory = get_session_factory()
    return UpdateProjectUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_project_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
        event_dispatcher=get_event_dispatcher(),
        media_publication_port=get_media_publication_port(),
    )


def build_delete_project_use_case() -> DeleteProjectUseCase:
    session_factory = get_session_factory()
    return DeleteProjectUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_project_repository_factory(),
    )


def build_publish_project_use_case() -> PublishProjectUseCase:
    session_factory = get_session_factory()
    return PublishProjectUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_project_repository_factory(),
        event_dispatcher=get_event_dispatcher(),
        media_publication_port=get_media_publication_port(),
    )


def build_archive_project_use_case() -> ArchiveProjectUseCase:
    session_factory = get_session_factory()
    return ArchiveProjectUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_project_repository_factory(),
        event_dispatcher=get_event_dispatcher(),
    )


def build_get_project_use_case() -> GetProjectUseCase:
    session_factory = get_session_factory()
    return GetProjectUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_project_repository_factory(),
    )


def build_list_projects_use_case() -> ListProjectsUseCase:
    session_factory = get_session_factory()
    return ListProjectsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_project_repository_factory(),
    )


def build_public_project_read_repository(session: AsyncSession):
    from modules.projects.infrastructure.repositories.sqlalchemy_public_project_read_repository import (  # noqa: E501
        SqlAlchemyPublicProjectReadRepository,
    )

    return SqlAlchemyPublicProjectReadRepository(session)


def _public_project_read_repository_factory():
    from modules.projects.domain.repositories.public_project_read_repository import (
        PublicProjectReadRepository,
    )

    return cast(
        Callable[[object], PublicProjectReadRepository],
        build_public_project_read_repository,
    )


def build_list_public_projects_use_case():
    from modules.projects.application.use_cases.public_project_use_cases import (
        ListPublicProjectsUseCase,
    )

    session_factory = get_session_factory()
    return ListPublicProjectsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_public_project_read_repository_factory(),
    )


def build_get_public_project_by_slug_use_case():
    from modules.projects.application.use_cases.public_project_use_cases import (
        GetPublicProjectBySlugUseCase,
    )

    session_factory = get_session_factory()
    return GetPublicProjectBySlugUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_public_project_read_repository_factory(),
    )


def build_get_public_related_projects_use_case():
    from infra.bootstrap.search import build_get_related_projects_use_case
    from modules.projects.application.use_cases.get_public_related_projects_use_case import (  # noqa: E501
        GetPublicRelatedProjectsUseCase,
    )

    return GetPublicRelatedProjectsUseCase(
        get_public_project_by_slug_use_case=build_get_public_project_by_slug_use_case(),
        get_related_projects_use_case=build_get_related_projects_use_case(),
    )
