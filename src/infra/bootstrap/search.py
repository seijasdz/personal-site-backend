from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.bootstrap.observability import get_performance_monitor_port
from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.search.application.use_cases.get_related_ai_showcase_entries_use_case import (  # noqa: E501
    GetRelatedAiShowcaseEntriesUseCase,
)
from modules.search.application.use_cases.get_related_ai_showcase_entries_use_case import (  # noqa: E501
    RepositoryFactory as AiShowcaseDiscoveryRepositoryFactory,
)
from modules.search.application.use_cases.get_related_architecture_entries_use_case import (  # noqa: E501
    GetRelatedArchitectureEntriesUseCase,
)
from modules.search.application.use_cases.get_related_architecture_entries_use_case import (  # noqa: E501
    RepositoryFactory as ArchitectureDiscoveryRepositoryFactory,
)
from modules.search.application.use_cases.get_related_blog_posts_use_case import (
    GetRelatedBlogPostsUseCase,
)
from modules.search.application.use_cases.get_related_blog_posts_use_case import (
    RepositoryFactory as BlogDiscoveryRepositoryFactory,
)
from modules.search.application.use_cases.get_related_projects_use_case import (
    GetRelatedProjectsUseCase,
)
from modules.search.application.use_cases.get_related_projects_use_case import (
    RepositoryFactory as ProjectDiscoveryRepositoryFactory,
)
from modules.search.application.use_cases.search_ai_showcase_use_case import (
    RepositoryFactory as AiShowcaseSearchRepositoryFactory,
)
from modules.search.application.use_cases.search_ai_showcase_use_case import (
    SearchAiShowcaseUseCase,
)
from modules.search.application.use_cases.search_architecture_use_case import (
    RepositoryFactory as ArchitectureSearchRepositoryFactory,
)
from modules.search.application.use_cases.search_architecture_use_case import (
    SearchArchitectureUseCase,
)
from modules.search.application.use_cases.search_blog_use_case import (
    RepositoryFactory as BlogSearchRepositoryFactory,
)
from modules.search.application.use_cases.search_blog_use_case import (
    SearchBlogUseCase,
)
from modules.search.application.use_cases.search_content_use_case import (
    RepositoryFactory as SearchRepositoryFactory,
)
from modules.search.application.use_cases.search_content_use_case import (
    SearchContentUseCase,
)
from modules.search.application.use_cases.search_projects_use_case import (
    RepositoryFactory as ProjectSearchRepositoryFactory,
)
from modules.search.application.use_cases.search_projects_use_case import (
    SearchProjectsUseCase,
)
from modules.search.domain.repositories.discovery_repositories import (
    AiShowcaseDiscoveryRepository,
    ArchitectureDiscoveryRepository,
    BlogDiscoveryRepository,
    ProjectDiscoveryRepository,
)
from modules.search.domain.repositories.search_repositories import (
    AiShowcaseSearchRepository,
    ArchitectureSearchRepository,
    BlogSearchRepository,
    ProjectSearchRepository,
    SearchRepository,
)
from modules.search.infrastructure.repositories.sqlalchemy_ai_showcase_discovery_repository import (  # noqa: E501
    SqlAlchemyAiShowcaseDiscoveryRepository,
)
from modules.search.infrastructure.repositories.sqlalchemy_ai_showcase_search_repository import (  # noqa: E501
    SqlAlchemyAiShowcaseSearchRepository,
)
from modules.search.infrastructure.repositories.sqlalchemy_architecture_discovery_repository import (  # noqa: E501
    SqlAlchemyArchitectureDiscoveryRepository,
)
from modules.search.infrastructure.repositories.sqlalchemy_architecture_search_repository import (  # noqa: E501
    SqlAlchemyArchitectureSearchRepository,
)
from modules.search.infrastructure.repositories.sqlalchemy_blog_discovery_repository import (  # noqa: E501
    SqlAlchemyBlogDiscoveryRepository,
)
from modules.search.infrastructure.repositories.sqlalchemy_blog_search_repository import (  # noqa: E501
    SqlAlchemyBlogSearchRepository,
)
from modules.search.infrastructure.repositories.sqlalchemy_project_discovery_repository import (  # noqa: E501
    SqlAlchemyProjectDiscoveryRepository,
)
from modules.search.infrastructure.repositories.sqlalchemy_project_search_repository import (  # noqa: E501
    SqlAlchemyProjectSearchRepository,
)
from modules.search.infrastructure.repositories.sqlalchemy_search_repository import (
    SqlAlchemySearchRepository,
)


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return create_session_factory()


def build_search_repository(session: AsyncSession) -> SearchRepository:
    return SqlAlchemySearchRepository(session)


def build_project_search_repository(session: AsyncSession) -> ProjectSearchRepository:
    return SqlAlchemyProjectSearchRepository(session)


def build_blog_search_repository(session: AsyncSession) -> BlogSearchRepository:
    return SqlAlchemyBlogSearchRepository(session)


def build_architecture_search_repository(
    session: AsyncSession,
) -> ArchitectureSearchRepository:
    return SqlAlchemyArchitectureSearchRepository(session)


def build_ai_showcase_search_repository(
    session: AsyncSession,
) -> AiShowcaseSearchRepository:
    return SqlAlchemyAiShowcaseSearchRepository(session)


def _search_repository_factory() -> SearchRepositoryFactory:
    return cast(SearchRepositoryFactory, build_search_repository)


def _project_search_repository_factory() -> ProjectSearchRepositoryFactory:
    return cast(ProjectSearchRepositoryFactory, build_project_search_repository)


def _blog_search_repository_factory() -> BlogSearchRepositoryFactory:
    return cast(BlogSearchRepositoryFactory, build_blog_search_repository)


def _architecture_search_repository_factory() -> ArchitectureSearchRepositoryFactory:
    return cast(
        ArchitectureSearchRepositoryFactory,
        build_architecture_search_repository,
    )


def _ai_showcase_search_repository_factory() -> AiShowcaseSearchRepositoryFactory:
    return cast(
        AiShowcaseSearchRepositoryFactory,
        build_ai_showcase_search_repository,
    )


def build_search_content_use_case() -> SearchContentUseCase:
    session_factory = get_session_factory()
    return SearchContentUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_search_repository_factory(),
        performance_monitor=get_performance_monitor_port(),
    )


def build_search_projects_use_case() -> SearchProjectsUseCase:
    session_factory = get_session_factory()
    return SearchProjectsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_project_search_repository_factory(),
    )


def build_search_blog_use_case() -> SearchBlogUseCase:
    session_factory = get_session_factory()
    return SearchBlogUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_search_repository_factory(),
    )


def build_search_architecture_use_case() -> SearchArchitectureUseCase:
    session_factory = get_session_factory()
    return SearchArchitectureUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_architecture_search_repository_factory(),
    )


def build_search_ai_showcase_use_case() -> SearchAiShowcaseUseCase:
    session_factory = get_session_factory()
    return SearchAiShowcaseUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_ai_showcase_search_repository_factory(),
    )


def build_project_discovery_repository(
    session: AsyncSession,
) -> ProjectDiscoveryRepository:
    return SqlAlchemyProjectDiscoveryRepository(session)


def build_blog_discovery_repository(session: AsyncSession) -> BlogDiscoveryRepository:
    return SqlAlchemyBlogDiscoveryRepository(session)


def build_architecture_discovery_repository(
    session: AsyncSession,
) -> ArchitectureDiscoveryRepository:
    return SqlAlchemyArchitectureDiscoveryRepository(session)


def build_ai_showcase_discovery_repository(
    session: AsyncSession,
) -> AiShowcaseDiscoveryRepository:
    return SqlAlchemyAiShowcaseDiscoveryRepository(session)


def _project_discovery_repository_factory() -> ProjectDiscoveryRepositoryFactory:
    return cast(ProjectDiscoveryRepositoryFactory, build_project_discovery_repository)


def _blog_discovery_repository_factory() -> BlogDiscoveryRepositoryFactory:
    return cast(BlogDiscoveryRepositoryFactory, build_blog_discovery_repository)


def _architecture_discovery_repository_factory() -> (
    ArchitectureDiscoveryRepositoryFactory
):
    return cast(
        ArchitectureDiscoveryRepositoryFactory,
        build_architecture_discovery_repository,
    )


def _ai_showcase_discovery_repository_factory() -> AiShowcaseDiscoveryRepositoryFactory:
    return cast(
        AiShowcaseDiscoveryRepositoryFactory,
        build_ai_showcase_discovery_repository,
    )


def build_get_related_projects_use_case() -> GetRelatedProjectsUseCase:
    session_factory = get_session_factory()
    return GetRelatedProjectsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_project_discovery_repository_factory(),
        performance_monitor=get_performance_monitor_port(),
    )


def build_get_related_blog_posts_use_case() -> GetRelatedBlogPostsUseCase:
    session_factory = get_session_factory()
    return GetRelatedBlogPostsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_discovery_repository_factory(),
    )


def build_get_related_architecture_entries_use_case() -> (
    GetRelatedArchitectureEntriesUseCase
):
    session_factory = get_session_factory()
    return GetRelatedArchitectureEntriesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_architecture_discovery_repository_factory(),
    )


def build_get_related_ai_showcase_entries_use_case() -> (
    GetRelatedAiShowcaseEntriesUseCase
):
    session_factory = get_session_factory()
    return GetRelatedAiShowcaseEntriesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_ai_showcase_discovery_repository_factory(),
    )


def build_public_search_use_case():
    from modules.search.application.use_cases.public_search_use_case import (
        PublicSearchUseCase,
    )

    return PublicSearchUseCase(
        search_content_use_case=build_search_content_use_case(),
    )
