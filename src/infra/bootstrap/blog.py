from functools import lru_cache
from typing import cast

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infra.bootstrap.media import get_event_dispatcher, get_media_publication_port
from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.blog.application.use_cases.archive_blog_post_use_case import (
    ArchiveBlogPostUseCase,
)
from modules.blog.application.use_cases.blog_category_query_use_cases import (
    GetBlogCategoryUseCase,
    ListBlogCategoriesUseCase,
)
from modules.blog.application.use_cases.blog_post_query_use_cases import (
    GetBlogPostUseCase,
    ListBlogPostsUseCase,
)
from modules.blog.application.use_cases.blog_tag_query_use_cases import (
    GetBlogTagUseCase,
    ListBlogTagsUseCase,
)
from modules.blog.application.use_cases.create_blog_category_use_case import (
    CreateBlogCategoryUseCase,
)
from modules.blog.application.use_cases.create_blog_category_use_case import (
    RepositoryFactory as CategoryRepositoryFactory,
)
from modules.blog.application.use_cases.create_blog_post_use_case import (
    CategoryRepositoryFactory as PostCategoryRepositoryFactory,
)
from modules.blog.application.use_cases.create_blog_post_use_case import (
    CreateBlogPostUseCase,
)
from modules.blog.application.use_cases.create_blog_post_use_case import (
    RepositoryFactory as PostRepositoryFactory,
)
from modules.blog.application.use_cases.create_blog_post_use_case import (
    TagRepositoryFactory as PostTagRepositoryFactory,
)
from modules.blog.application.use_cases.create_blog_tag_use_case import (
    CreateBlogTagUseCase,
)
from modules.blog.application.use_cases.create_blog_tag_use_case import (
    RepositoryFactory as TagRepositoryFactory,
)
from modules.blog.application.use_cases.delete_blog_category_use_case import (
    DeleteBlogCategoryUseCase,
)
from modules.blog.application.use_cases.delete_blog_post_use_case import (
    DeleteBlogPostUseCase,
)
from modules.blog.application.use_cases.delete_blog_tag_use_case import (
    DeleteBlogTagUseCase,
)
from modules.blog.application.use_cases.publish_blog_post_use_case import (
    PublishBlogPostUseCase,
)
from modules.blog.application.use_cases.update_blog_category_use_case import (
    UpdateBlogCategoryUseCase,
)
from modules.blog.application.use_cases.update_blog_post_use_case import (
    UpdateBlogPostUseCase,
)
from modules.blog.application.use_cases.update_blog_tag_use_case import (
    UpdateBlogTagUseCase,
)
from modules.blog.domain.repositories.blog_category_repository import (
    BlogCategoryRepository,
)
from modules.blog.domain.repositories.blog_post_repository import BlogPostRepository
from modules.blog.domain.repositories.blog_tag_repository import BlogTagRepository
from modules.blog.infrastructure.repositories.sqlalchemy_blog_category_repository import (  # noqa: E501
    SqlAlchemyBlogCategoryRepository,
)
from modules.blog.infrastructure.repositories.sqlalchemy_blog_post_repository import (
    SqlAlchemyBlogPostRepository,
)
from modules.blog.infrastructure.repositories.sqlalchemy_blog_tag_repository import (
    SqlAlchemyBlogTagRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.media.infrastructure.providers.media_asset_existence_adapter import (
    MediaAssetExistenceAdapter,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)
from modules.technologies.infrastructure.providers.technology_existence_adapter import (
    TechnologyExistenceAdapter,
)


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return create_session_factory()


@lru_cache
def get_media_asset_existence_port() -> MediaAssetExistencePort:
    return MediaAssetExistenceAdapter(session_factory=get_session_factory())


@lru_cache
def get_technology_existence_port() -> TechnologyExistencePort:
    return TechnologyExistenceAdapter(session_factory=get_session_factory())


def build_blog_category_repository(session: AsyncSession) -> BlogCategoryRepository:
    return SqlAlchemyBlogCategoryRepository(session)


def build_blog_tag_repository(session: AsyncSession) -> BlogTagRepository:
    return SqlAlchemyBlogTagRepository(session)


def build_blog_post_repository(session: AsyncSession) -> BlogPostRepository:
    return SqlAlchemyBlogPostRepository(session)


def _blog_category_repository_factory() -> CategoryRepositoryFactory:
    return cast(CategoryRepositoryFactory, build_blog_category_repository)


def _blog_tag_repository_factory() -> TagRepositoryFactory:
    return cast(TagRepositoryFactory, build_blog_tag_repository)


def _blog_post_repository_factory() -> PostRepositoryFactory:
    return cast(PostRepositoryFactory, build_blog_post_repository)


def _post_category_repository_factory() -> PostCategoryRepositoryFactory:
    return cast(PostCategoryRepositoryFactory, build_blog_category_repository)


def _post_tag_repository_factory() -> PostTagRepositoryFactory:
    return cast(PostTagRepositoryFactory, build_blog_tag_repository)


def build_create_blog_category_use_case() -> CreateBlogCategoryUseCase:
    session_factory = get_session_factory()
    return CreateBlogCategoryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_category_repository_factory(),
    )


def build_update_blog_category_use_case() -> UpdateBlogCategoryUseCase:
    session_factory = get_session_factory()
    return UpdateBlogCategoryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_category_repository_factory(),
    )


def build_delete_blog_category_use_case() -> DeleteBlogCategoryUseCase:
    session_factory = get_session_factory()
    return DeleteBlogCategoryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_category_repository_factory(),
    )


def build_get_blog_category_use_case() -> GetBlogCategoryUseCase:
    session_factory = get_session_factory()
    return GetBlogCategoryUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_category_repository_factory(),
    )


def build_list_blog_categories_use_case() -> ListBlogCategoriesUseCase:
    session_factory = get_session_factory()
    return ListBlogCategoriesUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_category_repository_factory(),
    )


def build_create_blog_tag_use_case() -> CreateBlogTagUseCase:
    session_factory = get_session_factory()
    return CreateBlogTagUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_tag_repository_factory(),
    )


def build_update_blog_tag_use_case() -> UpdateBlogTagUseCase:
    session_factory = get_session_factory()
    return UpdateBlogTagUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_tag_repository_factory(),
    )


def build_delete_blog_tag_use_case() -> DeleteBlogTagUseCase:
    session_factory = get_session_factory()
    return DeleteBlogTagUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_tag_repository_factory(),
    )


def build_get_blog_tag_use_case() -> GetBlogTagUseCase:
    session_factory = get_session_factory()
    return GetBlogTagUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_tag_repository_factory(),
    )


def build_list_blog_tags_use_case() -> ListBlogTagsUseCase:
    session_factory = get_session_factory()
    return ListBlogTagsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_tag_repository_factory(),
    )


def build_create_blog_post_use_case() -> CreateBlogPostUseCase:
    session_factory = get_session_factory()
    return CreateBlogPostUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_post_repository_factory(),
        category_repository_factory=_post_category_repository_factory(),
        tag_repository_factory=_post_tag_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
    )


def build_update_blog_post_use_case() -> UpdateBlogPostUseCase:
    session_factory = get_session_factory()
    return UpdateBlogPostUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_post_repository_factory(),
        category_repository_factory=_post_category_repository_factory(),
        tag_repository_factory=_post_tag_repository_factory(),
        media_asset_existence_port=get_media_asset_existence_port(),
        technology_existence_port=get_technology_existence_port(),
        media_publication_port=get_media_publication_port(),
    )


def build_delete_blog_post_use_case() -> DeleteBlogPostUseCase:
    session_factory = get_session_factory()
    return DeleteBlogPostUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_post_repository_factory(),
    )


def build_publish_blog_post_use_case() -> PublishBlogPostUseCase:
    session_factory = get_session_factory()
    return PublishBlogPostUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_post_repository_factory(),
        event_dispatcher=get_event_dispatcher(),
        media_publication_port=get_media_publication_port(),
    )


def build_archive_blog_post_use_case() -> ArchiveBlogPostUseCase:
    session_factory = get_session_factory()
    return ArchiveBlogPostUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_post_repository_factory(),
        event_dispatcher=get_event_dispatcher(),
    )


def build_get_blog_post_use_case() -> GetBlogPostUseCase:
    session_factory = get_session_factory()
    return GetBlogPostUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_post_repository_factory(),
    )


def build_list_blog_posts_use_case() -> ListBlogPostsUseCase:
    session_factory = get_session_factory()
    return ListBlogPostsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_blog_post_repository_factory(),
    )


def build_public_blog_post_read_repository(session: AsyncSession):
    from modules.blog.infrastructure.repositories.sqlalchemy_public_blog_post_read_repository import (  # noqa: E501
        SqlAlchemyPublicBlogPostReadRepository,
    )

    return SqlAlchemyPublicBlogPostReadRepository(session)


def _public_blog_post_read_repository_factory():
    from collections.abc import Callable
    from typing import cast

    from modules.blog.domain.repositories.public_blog_post_read_repository import (
        PublicBlogPostReadRepository,
    )

    return cast(
        Callable[[object], PublicBlogPostReadRepository],
        build_public_blog_post_read_repository,
    )


def build_list_public_blog_posts_use_case():
    from modules.blog.application.use_cases.public_blog_post_use_cases import (
        ListPublicBlogPostsUseCase,
    )

    session_factory = get_session_factory()
    return ListPublicBlogPostsUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_public_blog_post_read_repository_factory(),
    )


def build_get_public_blog_post_by_slug_use_case():
    from modules.blog.application.use_cases.public_blog_post_use_cases import (
        GetPublicBlogPostBySlugUseCase,
    )

    session_factory = get_session_factory()
    return GetPublicBlogPostBySlugUseCase(
        unit_of_work_factory=lambda: create_unit_of_work(session_factory),
        repository_factory=_public_blog_post_read_repository_factory(),
    )


def build_get_public_related_blog_posts_use_case():
    from infra.bootstrap.search import build_get_related_blog_posts_use_case
    from modules.blog.application.use_cases.get_public_related_blog_posts_use_case import (  # noqa: E501
        GetPublicRelatedBlogPostsUseCase,
    )

    return GetPublicRelatedBlogPostsUseCase(
        get_public_blog_post_by_slug_use_case=build_get_public_blog_post_by_slug_use_case(),
        get_related_blog_posts_use_case=build_get_related_blog_posts_use_case(),
    )
