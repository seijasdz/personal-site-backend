from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.blog.application.commands.blog_tag_commands import UpdateBlogTagCommand
from modules.blog.application.dto.blog_tag_results import BlogTagResult
from modules.blog.application.exceptions.blog_application_errors import (
    BlogTagNotFoundError,
    InvalidBlogTagOperationError,
)
from modules.blog.application.mappers.blog_application_mapper import (
    BlogApplicationMapper,
)
from modules.blog.application.slug_resolution import resolve_blog_tag_slug
from modules.blog.domain.exceptions.blog_errors import InvalidBlogTagError
from modules.blog.domain.repositories.blog_tag_repository import BlogTagRepository
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], BlogTagRepository]


class UpdateBlogTagUseCase:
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

    async def execute(self, command: UpdateBlogTagCommand) -> BlogTagResult:
        slug = resolve_blog_tag_slug(
            name=command.name,
            slug=command.slug,
            slug_service=self._slug_service,
        )

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            tag = await repository.get_by_id(command.tag_id)
            if tag is None:
                raise BlogTagNotFoundError(
                    f"Blog tag not found: {command.tag_id!r}."
                )

            now = self._clock.now()
            try:
                tag.update(
                    name=command.name,
                    slug=slug.value,
                    updated_by=command.actor_id,
                    updated_at=now,
                )
            except InvalidBlogTagError as error:
                raise InvalidBlogTagOperationError(str(error)) from error

            await repository.save(tag)
            await unit_of_work.commit()

        return BlogApplicationMapper.to_blog_tag_result(tag)
