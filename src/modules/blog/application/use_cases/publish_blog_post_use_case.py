from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.events.event_dispatcher import EventDispatcher
from core.security.clock import Clock, SystemClock
from modules.blog.application.commands.blog_post_commands import PublishBlogPostCommand
from modules.blog.application.dto.blog_post_results import BlogPostResult
from modules.blog.application.exceptions.blog_application_errors import (
    BlogPostNotFoundError,
    InvalidBlogPostOperationError,
)
from modules.blog.application.mappers.blog_application_mapper import (
    BlogApplicationMapper,
)
from modules.blog.domain.events.blog_events import BlogPostPublishedEvent
from modules.blog.domain.exceptions.blog_errors import (
    BlogPostAlreadyDeletedError,
    InvalidBlogPostError,
)
from modules.blog.domain.repositories.blog_post_repository import BlogPostRepository
from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)

RepositoryFactory = Callable[[object], BlogPostRepository]


class PublishBlogPostUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        event_dispatcher: EventDispatcher,
        media_publication_port: MediaPublicationPort,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._event_dispatcher = event_dispatcher
        self._media_publication_port = media_publication_port
        self._clock = clock or SystemClock()

    async def execute(self, command: PublishBlogPostCommand) -> BlogPostResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            blog_post = await repository.get_by_id(command.blog_post_id)
            if blog_post is None:
                raise BlogPostNotFoundError(
                    f"Blog post not found: {command.blog_post_id!r}."
                )

            now = self._clock.now()
            try:
                blog_post.publish(updated_by=command.actor_id, updated_at=now)
            except (InvalidBlogPostError, BlogPostAlreadyDeletedError) as error:
                raise InvalidBlogPostOperationError(str(error)) from error

            await repository.save(blog_post)
            await self._media_publication_port.publish_referenced_media_in_session(
                unit_of_work.session,
                blog_post.cover_media_id,
            )
            await unit_of_work.commit()

        await self._event_dispatcher.dispatch(
            BlogPostPublishedEvent(blog_post_id=blog_post.id, slug=blog_post.slug)
        )

        return BlogApplicationMapper.to_blog_post_result(blog_post)
