from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.blog.application.commands.blog_post_commands import DeleteBlogPostCommand
from modules.blog.application.exceptions.blog_application_errors import (
    BlogPostNotFoundError,
    InvalidBlogPostOperationError,
)
from modules.blog.domain.exceptions.blog_errors import BlogPostAlreadyDeletedError
from modules.blog.domain.repositories.blog_post_repository import BlogPostRepository

RepositoryFactory = Callable[[object], BlogPostRepository]


class DeleteBlogPostUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._clock = clock or SystemClock()

    async def execute(self, command: DeleteBlogPostCommand) -> None:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            blog_post = await repository.get_by_id(command.blog_post_id)
            if blog_post is None:
                raise BlogPostNotFoundError(
                    f"Blog post not found: {command.blog_post_id!r}."
                )

            now = self._clock.now()
            try:
                blog_post.soft_delete(at=now, deleted_by=command.actor_id)
            except BlogPostAlreadyDeletedError as error:
                raise InvalidBlogPostOperationError(str(error)) from error

            await repository.save(blog_post)
            await unit_of_work.commit()
