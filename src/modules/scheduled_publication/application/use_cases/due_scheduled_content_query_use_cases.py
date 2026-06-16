from __future__ import annotations

from collections.abc import Callable

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from core.security.clock import Clock, SystemClock
from modules.scheduled_publication.application.queries.scheduled_publication_queries import (  # noqa: E501
    GetDueScheduledAiShowcaseEntriesQuery,
    GetDueScheduledArchitectureEntriesQuery,
    GetDueScheduledBlogPostsQuery,
)
from modules.scheduled_publication.domain.read_models.due_scheduled_content_item import (  # noqa: E501
    DueScheduledContentItem,
)
from modules.scheduled_publication.domain.repositories.due_scheduled_content_read_repositories import (  # noqa: E501
    DueScheduledAiShowcaseEntryReadRepository,
    DueScheduledArchitectureEntryReadRepository,
    DueScheduledBlogPostReadRepository,
)


class GetDueScheduledBlogPostsUseCase:
    def __init__(
        self,
        *,
        session_factory: async_sessionmaker[AsyncSession],
        repository_factory: Callable[
            [AsyncSession],
            DueScheduledBlogPostReadRepository,
        ],
        clock: Clock | None = None,
    ) -> None:
        self._session_factory = session_factory
        self._repository_factory = repository_factory
        self._clock = clock or SystemClock()

    async def execute(
        self,
        query: GetDueScheduledBlogPostsQuery,
    ) -> list[DueScheduledContentItem]:
        async with self._session_factory() as session:
            repository = self._repository_factory(session)
            return await repository.list_due_for_publication(
                reference_time=self._clock.now(),
                limit=query.limit,
            )


class GetDueScheduledArchitectureEntriesUseCase:
    def __init__(
        self,
        *,
        session_factory: async_sessionmaker[AsyncSession],
        repository_factory: Callable[
            [AsyncSession],
            DueScheduledArchitectureEntryReadRepository,
        ],
        clock: Clock | None = None,
    ) -> None:
        self._session_factory = session_factory
        self._repository_factory = repository_factory
        self._clock = clock or SystemClock()

    async def execute(
        self,
        query: GetDueScheduledArchitectureEntriesQuery,
    ) -> list[DueScheduledContentItem]:
        async with self._session_factory() as session:
            repository = self._repository_factory(session)
            return await repository.list_due_for_publication(
                reference_time=self._clock.now(),
                limit=query.limit,
            )


class GetDueScheduledAiShowcaseEntriesUseCase:
    def __init__(
        self,
        *,
        session_factory: async_sessionmaker[AsyncSession],
        repository_factory: Callable[
            [AsyncSession],
            DueScheduledAiShowcaseEntryReadRepository,
        ],
        clock: Clock | None = None,
    ) -> None:
        self._session_factory = session_factory
        self._repository_factory = repository_factory
        self._clock = clock or SystemClock()

    async def execute(
        self,
        query: GetDueScheduledAiShowcaseEntriesQuery,
    ) -> list[DueScheduledContentItem]:
        async with self._session_factory() as session:
            repository = self._repository_factory(session)
            return await repository.list_due_for_publication(
                reference_time=self._clock.now(),
                limit=query.limit,
            )
