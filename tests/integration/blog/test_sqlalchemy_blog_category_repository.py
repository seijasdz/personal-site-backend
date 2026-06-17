from datetime import UTC, datetime
from uuid import UUID

import pytest
from sqlalchemy import func, select
from tests.unit.auth.conftest import UserFactory
from tests.unit.blog.conftest import BlogCategoryFactory, BlogPostFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from modules.blog.infrastructure.database.blog_category_model import BlogCategoryModel
from modules.blog.infrastructure.database.blog_post_model import BlogPostModel
from modules.blog.infrastructure.repositories.sqlalchemy_blog_category_repository import (  # noqa: E501
    SqlAlchemyBlogCategoryRepository,
)
from modules.blog.infrastructure.repositories.sqlalchemy_blog_post_repository import (
    SqlAlchemyBlogPostRepository,
)


async def _seed_user(session_factory, *, email: str) -> UUID:
    user = UserFactory.create(
        email=email,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    async with session_factory() as session:
        await SqlAlchemyUserRepository(session).save(user)
        await session.commit()
    return user.id


@pytest.mark.asyncio
async def test_delete_blog_category_cascades_posts(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory, email="category-delete@example.com")
    category = BlogCategoryFactory.create(
        id=uuid7(),
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    other_category = BlogCategoryFactory.create(
        id=uuid7(),
        slug="other-category",
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    post = BlogPostFactory.create(
        id=uuid7(),
        slug="post-in-deleted-category",
        category_id=category.id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    surviving_post = BlogPostFactory.create(
        id=uuid7(),
        slug="post-in-other-category",
        category_id=other_category.id,
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    async with session_factory() as session:
        category_repository = SqlAlchemyBlogCategoryRepository(session)
        await category_repository.save(category)
        await category_repository.save(other_category)
        post_repository = SqlAlchemyBlogPostRepository(session)
        await post_repository.save(post)
        await post_repository.save(surviving_post)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyBlogCategoryRepository(session)
        await repository.delete(category.id)
        await session.commit()

    async with session_factory() as session:
        category_count = await session.scalar(
            select(func.count())
            .select_from(BlogCategoryModel)
            .where(BlogCategoryModel.id == category.id)
        )
        deleted_post_count = await session.scalar(
            select(func.count())
            .select_from(BlogPostModel)
            .where(BlogPostModel.id == post.id)
        )
        post_repository = SqlAlchemyBlogPostRepository(session)
        loaded_surviving_post = await post_repository.get_by_id(surviving_post.id)

    assert category_count == 0
    assert deleted_post_count == 0
    assert loaded_surviving_post is not None
    assert loaded_surviving_post.category_id == other_category.id
