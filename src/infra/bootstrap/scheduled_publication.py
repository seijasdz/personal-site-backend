from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.bootstrap.ai import build_publish_ai_showcase_entry_use_case
from infra.bootstrap.architecture import build_publish_architecture_entry_use_case
from infra.bootstrap.background_jobs import get_background_job_provider
from infra.bootstrap.blog import build_publish_blog_post_use_case
from infra.database.session import create_session_factory
from modules.scheduled_publication.application.services.scheduled_publication_service import (  # noqa: E501
    ScheduledPublicationService,
)
from modules.scheduled_publication.application.use_cases.due_scheduled_content_query_use_cases import (  # noqa: E501
    GetDueScheduledAiShowcaseEntriesUseCase,
    GetDueScheduledArchitectureEntriesUseCase,
    GetDueScheduledBlogPostsUseCase,
)
from modules.scheduled_publication.application.use_cases.process_due_scheduled_publications_use_case import (  # noqa: E501
    ProcessDueScheduledPublicationsUseCase,
)
from modules.scheduled_publication.application.use_cases.publish_scheduled_content_use_cases import (  # noqa: E501
    PublishScheduledAiShowcaseEntryUseCase,
    PublishScheduledArchitectureEntryUseCase,
    PublishScheduledBlogPostUseCase,
)
from modules.scheduled_publication.domain.repositories.due_scheduled_content_read_repositories import (  # noqa: E501
    DueScheduledAiShowcaseEntryReadRepository,
    DueScheduledArchitectureEntryReadRepository,
    DueScheduledBlogPostReadRepository,
)
from modules.scheduled_publication.infrastructure.repositories.sqlalchemy_due_scheduled_ai_showcase_entry_read_repository import (  # noqa: E501
    SqlAlchemyDueScheduledAiShowcaseEntryReadRepository,
)
from modules.scheduled_publication.infrastructure.repositories.sqlalchemy_due_scheduled_architecture_entry_read_repository import (  # noqa: E501
    SqlAlchemyDueScheduledArchitectureEntryReadRepository,
)
from modules.scheduled_publication.infrastructure.repositories.sqlalchemy_due_scheduled_blog_post_read_repository import (  # noqa: E501
    SqlAlchemyDueScheduledBlogPostReadRepository,
)


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return create_session_factory()


def build_due_scheduled_blog_post_read_repository(
    session: AsyncSession,
) -> DueScheduledBlogPostReadRepository:
    return SqlAlchemyDueScheduledBlogPostReadRepository(session)


def build_due_scheduled_architecture_entry_read_repository(
    session: AsyncSession,
) -> DueScheduledArchitectureEntryReadRepository:
    return SqlAlchemyDueScheduledArchitectureEntryReadRepository(session)


def build_due_scheduled_ai_showcase_entry_read_repository(
    session: AsyncSession,
) -> DueScheduledAiShowcaseEntryReadRepository:
    return SqlAlchemyDueScheduledAiShowcaseEntryReadRepository(session)


def build_get_due_scheduled_blog_posts_use_case() -> GetDueScheduledBlogPostsUseCase:
    session_factory = get_session_factory()
    return GetDueScheduledBlogPostsUseCase(
        session_factory=session_factory,
        repository_factory=cast(
            type(build_due_scheduled_blog_post_read_repository),
            build_due_scheduled_blog_post_read_repository,
        ),
    )


def build_get_due_scheduled_architecture_entries_use_case() -> (
    GetDueScheduledArchitectureEntriesUseCase
):
    session_factory = get_session_factory()
    return GetDueScheduledArchitectureEntriesUseCase(
        session_factory=session_factory,
        repository_factory=cast(
            type(build_due_scheduled_architecture_entry_read_repository),
            build_due_scheduled_architecture_entry_read_repository,
        ),
    )


def build_get_due_scheduled_ai_showcase_entries_use_case() -> (
    GetDueScheduledAiShowcaseEntriesUseCase
):
    session_factory = get_session_factory()
    return GetDueScheduledAiShowcaseEntriesUseCase(
        session_factory=session_factory,
        repository_factory=cast(
            type(build_due_scheduled_ai_showcase_entry_read_repository),
            build_due_scheduled_ai_showcase_entry_read_repository,
        ),
    )


def build_scheduled_publication_service() -> ScheduledPublicationService:
    return ScheduledPublicationService(
        get_due_blog_posts_use_case=build_get_due_scheduled_blog_posts_use_case(),
        get_due_architecture_entries_use_case=(
            build_get_due_scheduled_architecture_entries_use_case()
        ),
        get_due_ai_showcase_entries_use_case=(
            build_get_due_scheduled_ai_showcase_entries_use_case()
        ),
        background_job_provider=get_background_job_provider(),
    )


def build_process_due_scheduled_publications_use_case() -> (
    ProcessDueScheduledPublicationsUseCase
):
    return ProcessDueScheduledPublicationsUseCase(
        scheduled_publication_service=build_scheduled_publication_service(),
    )


def build_publish_scheduled_blog_post_use_case() -> PublishScheduledBlogPostUseCase:
    return PublishScheduledBlogPostUseCase(
        publish_blog_post_use_case=build_publish_blog_post_use_case(),
    )


def build_publish_scheduled_architecture_entry_use_case() -> (
    PublishScheduledArchitectureEntryUseCase
):
    return PublishScheduledArchitectureEntryUseCase(
        publish_architecture_entry_use_case=build_publish_architecture_entry_use_case(),
    )


def build_publish_scheduled_ai_showcase_entry_use_case() -> (
    PublishScheduledAiShowcaseEntryUseCase
):
    return PublishScheduledAiShowcaseEntryUseCase(
        publish_ai_showcase_entry_use_case=build_publish_ai_showcase_entry_use_case(),
    )
