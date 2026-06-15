from datetime import UTC, datetime
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker
from tests.unit.auth.conftest import UserFactory
from tests.unit.blog.conftest import (
    BlogCategoryFactory,
    BlogPostFactory,
    BlogTagFactory,
)
from tests.unit.technologies.conftest import TechnologyFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from modules.blog.domain.exceptions.blog_errors import DuplicateBlogPostSlugError
from modules.blog.domain.value_objects.blog_post_related_post_link import (
    BlogPostRelatedPostLink,
)
from modules.blog.domain.value_objects.blog_post_tag_link import BlogPostTagLink
from modules.blog.domain.value_objects.blog_post_technology_link import (
    BlogPostTechnologyLink,
)
from modules.blog.infrastructure.repositories.sqlalchemy_blog_category_repository import (  # noqa: E501
    SqlAlchemyBlogCategoryRepository,
)
from modules.blog.infrastructure.repositories.sqlalchemy_blog_post_repository import (
    SqlAlchemyBlogPostRepository,
)
from modules.blog.infrastructure.repositories.sqlalchemy_blog_tag_repository import (
    SqlAlchemyBlogTagRepository,
)
from modules.technologies.infrastructure.repositories.sqlalchemy_technology_repository import (  # noqa: E501
    SqlAlchemyTechnologyRepository,
)


async def _seed_user(session_factory: async_sessionmaker) -> UUID:
    user = UserFactory.create(
        email="blog-test@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    async with session_factory() as session:
        await SqlAlchemyUserRepository(session).save(user)
        await session.commit()
    return user.id


async def _seed_category(
    session_factory: async_sessionmaker,
    *,
    user_id: UUID,
) -> UUID:
    category = BlogCategoryFactory.create(
        id=uuid7(),
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    async with session_factory() as session:
        await SqlAlchemyBlogCategoryRepository(session).save(category)
        await session.commit()
    return category.id


@pytest.mark.asyncio
async def test_repository_save_and_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    category_id = await _seed_category(session_factory, user_id=user_id)
    post = BlogPostFactory.create(
        id=uuid7(),
        slug="building-apis",
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        await repository.save(post)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        loaded = await repository.get_by_id(post.id)

    assert loaded is not None
    assert loaded.slug == "building-apis"


@pytest.mark.asyncio
async def test_repository_get_by_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    category_id = await _seed_category(session_factory, user_id=user_id)
    post = BlogPostFactory.create(
        id=uuid7(),
        slug="searchable-post",
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        await repository.save(post)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        loaded = await repository.get_by_slug("searchable-post")

    assert loaded is not None
    assert loaded.id == post.id


@pytest.mark.asyncio
async def test_repository_enforces_unique_slug(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    category_id = await _seed_category(session_factory, user_id=user_id)
    first = BlogPostFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        title="First",
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    second = BlogPostFactory.create(
        id=uuid7(),
        slug="duplicate-slug",
        title="Second",
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        await repository.save(first)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        with pytest.raises(DuplicateBlogPostSlugError):
            await repository.save(second)
            await session.commit()


@pytest.mark.asyncio
async def test_repository_persists_join_tables(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    category_id = await _seed_category(session_factory, user_id=user_id)
    tag = BlogTagFactory.create(
        id=uuid7(),
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    technology = TechnologyFactory.create(
        id=uuid7(),
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    related = BlogPostFactory.create(
        id=uuid7(),
        slug="related-post",
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    post = BlogPostFactory.create(
        id=uuid7(),
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        tags=[BlogPostTagLink(tag_id=tag.id)],
        technologies=[
            BlogPostTechnologyLink(technology_id=technology.id, display_order=0)
        ],
        related_posts=[
            BlogPostRelatedPostLink(related_post_id=related.id, display_order=0)
        ],
    )

    async with session_factory() as session:
        await SqlAlchemyBlogTagRepository(session).save(tag)
        await SqlAlchemyTechnologyRepository(session).save(technology)
        repository = SqlAlchemyBlogPostRepository(session)
        await repository.save(related)
        await repository.save(post)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        loaded = await repository.get_by_id(post.id)

    assert loaded is not None
    assert len(loaded.tags) == 1
    assert len(loaded.technologies) == 1
    assert len(loaded.related_posts) == 1


@pytest.mark.asyncio
async def test_repository_soft_delete_excludes_from_get_by_id(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    category_id = await _seed_category(session_factory, user_id=user_id)
    post = BlogPostFactory.create(
        id=uuid7(),
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        await repository.save(post)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        loaded = await repository.get_by_id(post.id)
        assert loaded is not None
        loaded.soft_delete(
            at=datetime(2026, 1, 2, tzinfo=UTC),
            deleted_by=user_id,
        )
        await repository.save(loaded)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        loaded = await repository.get_by_id(post.id)

    assert loaded is None


@pytest.mark.asyncio
async def test_repository_generates_search_vector(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    category_id = await _seed_category(session_factory, user_id=user_id)
    post = BlogPostFactory.create(
        id=uuid7(),
        title="Search Title",
        excerpt="Search Excerpt",
        content="Search Content",
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        await repository.save(post)
        await session.commit()

    async with session_factory() as session:
        result = await session.execute(
            text(
                "SELECT search_vector IS NOT NULL "
                "FROM blog_posts WHERE id = :blog_post_id"
            ),
            {"blog_post_id": post.id},
        )

    assert result.scalar_one() is True


@pytest.mark.asyncio
async def test_repository_exists_returns_false_for_deleted_post(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    category_id = await _seed_category(session_factory, user_id=user_id)
    post = BlogPostFactory.create(
        id=uuid7(),
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        deleted_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        await repository.save(post)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        exists = await repository.exists(post.id)

    assert exists is False
