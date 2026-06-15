from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from modules.blog.application.commands.blog_tag_commands import DeleteBlogTagCommand
from modules.blog.application.exceptions.blog_application_errors import (
    BlogTagNotFoundError,
)
from modules.blog.domain.repositories.blog_tag_repository import BlogTagRepository

RepositoryFactory = Callable[[object], BlogTagRepository]


class DeleteBlogTagUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, command: DeleteBlogTagCommand) -> None:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            tag = await repository.get_by_id(command.tag_id)
            if tag is None:
                raise BlogTagNotFoundError(
                    f"Blog tag not found: {command.tag_id!r}."
                )

            await repository.delete(command.tag_id)
            await unit_of_work.commit()
