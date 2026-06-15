from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from modules.blog.application.commands.blog_category_commands import (
    DeleteBlogCategoryCommand,
)
from modules.blog.application.exceptions.blog_application_errors import (
    BlogCategoryNotFoundError,
)
from modules.blog.domain.repositories.blog_category_repository import (
    BlogCategoryRepository,
)

RepositoryFactory = Callable[[object], BlogCategoryRepository]


class DeleteBlogCategoryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, command: DeleteBlogCategoryCommand) -> None:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            category = await repository.get_by_id(command.category_id)
            if category is None:
                raise BlogCategoryNotFoundError(
                    f"Blog category not found: {command.category_id!r}."
                )

            await repository.delete(command.category_id)
            await unit_of_work.commit()
