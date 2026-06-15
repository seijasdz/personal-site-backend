from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.blog.application.commands.blog_category_commands import (
    UpdateBlogCategoryCommand,
)
from modules.blog.application.dto.blog_category_results import BlogCategoryResult
from modules.blog.application.exceptions.blog_application_errors import (
    BlogCategoryNotFoundError,
    InvalidBlogCategoryOperationError,
)
from modules.blog.application.mappers.blog_application_mapper import (
    BlogApplicationMapper,
)
from modules.blog.application.slug_resolution import resolve_blog_category_slug
from modules.blog.domain.exceptions.blog_errors import InvalidBlogCategoryError
from modules.blog.domain.repositories.blog_category_repository import (
    BlogCategoryRepository,
)
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], BlogCategoryRepository]


class UpdateBlogCategoryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        slug_service: SlugService | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._slug_service = slug_service or DefaultSlugService()
        self._clock = clock or SystemClock()

    async def execute(self, command: UpdateBlogCategoryCommand) -> BlogCategoryResult:
        slug = resolve_blog_category_slug(
            name=command.name,
            slug=command.slug,
            slug_service=self._slug_service,
        )

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            category = await repository.get_by_id(command.category_id)
            if category is None:
                raise BlogCategoryNotFoundError(
                    f"Blog category not found: {command.category_id!r}."
                )

            now = self._clock.now()
            try:
                category.update(
                    name=command.name,
                    slug=slug.value,
                    updated_by=command.actor_id,
                    updated_at=now,
                    description=command.description,
                )
            except InvalidBlogCategoryError as error:
                raise InvalidBlogCategoryOperationError(str(error)) from error

            await repository.save(category)
            await unit_of_work.commit()

        return BlogApplicationMapper.to_blog_category_result(category)
