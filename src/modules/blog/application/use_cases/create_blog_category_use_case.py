from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from core.uuid7 import uuid7
from modules.blog.application.commands.blog_category_commands import (
    CreateBlogCategoryCommand,
)
from modules.blog.application.dto.blog_category_results import BlogCategoryResult
from modules.blog.application.exceptions.blog_application_errors import (
    InvalidBlogCategoryOperationError,
)
from modules.blog.application.mappers.blog_application_mapper import (
    BlogApplicationMapper,
)
from modules.blog.application.slug_resolution import resolve_blog_category_slug
from modules.blog.domain.entities.blog_category import BlogCategory
from modules.blog.domain.exceptions.blog_errors import InvalidBlogCategoryError
from modules.blog.domain.repositories.blog_category_repository import (
    BlogCategoryRepository,
)
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], BlogCategoryRepository]


class CreateBlogCategoryUseCase:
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

    async def execute(self, command: CreateBlogCategoryCommand) -> BlogCategoryResult:
        slug = resolve_blog_category_slug(
            name=command.name,
            slug=command.slug,
            slug_service=self._slug_service,
        )
        now = self._clock.now()
        try:
            category = BlogCategory.create(
                id=uuid7(),
                name=command.name,
                slug=slug.value,
                created_by=command.actor_id,
                created_at=now,
                description=command.description,
            )
        except InvalidBlogCategoryError as error:
            raise InvalidBlogCategoryOperationError(str(error)) from error

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            await repository.save(category)
            await unit_of_work.commit()

        return BlogApplicationMapper.to_blog_category_result(category)
