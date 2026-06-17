from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.blog.application.commands.blog_post_commands import UpdateBlogPostCommand
from modules.blog.application.dto.blog_post_results import BlogPostResult
from modules.blog.application.exceptions.blog_application_errors import (
    BlogPostNotFoundError,
    InvalidBlogPostOperationError,
)
from modules.blog.application.mappers.blog_application_mapper import (
    BlogApplicationMapper,
)
from modules.blog.application.slug_resolution import resolve_blog_post_slug
from modules.blog.application.use_cases.reference_validation import (
    validate_blog_post_references,
)
from modules.blog.domain.exceptions.blog_errors import (
    BlogPostAlreadyDeletedError,
    DuplicateBlogPostTagError,
    DuplicateBlogPostTechnologyError,
    DuplicateRelatedBlogPostError,
    InvalidBlogPostError,
    SelfRelatedBlogPostError,
)
from modules.blog.domain.repositories.blog_category_repository import (
    BlogCategoryRepository,
)
from modules.blog.domain.repositories.blog_post_repository import BlogPostRepository
from modules.blog.domain.repositories.blog_tag_repository import BlogTagRepository
from modules.blog.domain.services.reading_time_calculator import ReadingTimeCalculator
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)
from modules.media.application.publish_referenced_media import (
    publish_cover_media_for_published_content,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], BlogPostRepository]
CategoryRepositoryFactory = Callable[[object], BlogCategoryRepository]
TagRepositoryFactory = Callable[[object], BlogTagRepository]


class UpdateBlogPostUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        category_repository_factory: CategoryRepositoryFactory,
        tag_repository_factory: TagRepositoryFactory,
        media_asset_existence_port: MediaAssetExistencePort,
        technology_existence_port: TechnologyExistencePort,
        media_publication_port: MediaPublicationPort,
        reading_time_calculator: ReadingTimeCalculator | None = None,
        slug_service: SlugService | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._category_repository_factory = category_repository_factory
        self._tag_repository_factory = tag_repository_factory
        self._media_asset_existence_port = media_asset_existence_port
        self._technology_existence_port = technology_existence_port
        self._media_publication_port = media_publication_port
        self._reading_time_calculator = (
            reading_time_calculator or ReadingTimeCalculator()
        )
        self._slug_service = slug_service or DefaultSlugService()
        self._clock = clock or SystemClock()

    async def execute(self, command: UpdateBlogPostCommand) -> BlogPostResult:
        slug = resolve_blog_post_slug(
            title=command.title,
            slug=command.slug,
            slug_service=self._slug_service,
        )
        reading_time = self._reading_time_calculator.calculate(command.content)

        async with self._unit_of_work_factory() as unit_of_work:
            session = unit_of_work.session
            repository = self._repository_factory(session)
            category_repository = self._category_repository_factory(session)
            tag_repository = self._tag_repository_factory(session)

            blog_post = await repository.get_by_id(command.blog_post_id)
            if blog_post is None:
                raise BlogPostNotFoundError(
                    f"Blog post not found: {command.blog_post_id!r}."
                )

            await validate_blog_post_references(
                blog_post_id=blog_post.id,
                category_id=command.category_id,
                cover_media_id=command.cover_media_id,
                tags=command.tags,
                technologies=command.technologies,
                related_posts=command.related_posts,
                blog_category_repository=category_repository,
                blog_tag_repository=tag_repository,
                blog_post_repository=repository,
                media_asset_existence_port=self._media_asset_existence_port,
                technology_existence_port=self._technology_existence_port,
            )

            now = self._clock.now()
            try:
                blog_post.update(
                    title=command.title,
                    slug=slug.value,
                    excerpt=command.excerpt,
                    content=command.content,
                    reading_time=reading_time,
                    category_id=command.category_id,
                    is_featured=command.is_featured,
                    updated_by=command.actor_id,
                    updated_at=now,
                    publish_at=command.publish_at,
                    seo_meta=BlogApplicationMapper.resolve_seo_meta(command.seo_meta),
                    cover_media_id=command.cover_media_id,
                    tags=BlogApplicationMapper.to_tag_links(command.tags),
                    technologies=BlogApplicationMapper.to_technology_links(
                        command.technologies
                    ),
                    related_posts=BlogApplicationMapper.to_related_post_links(
                        command.related_posts
                    ),
                )
            except (
                InvalidBlogPostError,
                BlogPostAlreadyDeletedError,
                DuplicateBlogPostTagError,
                DuplicateBlogPostTechnologyError,
                DuplicateRelatedBlogPostError,
                SelfRelatedBlogPostError,
            ) as error:
                raise InvalidBlogPostOperationError(str(error)) from error

            await repository.save(blog_post)
            await publish_cover_media_for_published_content(
                media_publication_port=self._media_publication_port,
                session=unit_of_work.session,
                cover_media_id=blog_post.cover_media_id,
                publication_status=blog_post.publication_status,
            )
            await unit_of_work.commit()

        return BlogApplicationMapper.to_blog_post_result(blog_post)
