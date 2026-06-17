from datetime import UTC, datetime
from uuid import UUID

import pytest
from sqlalchemy import func, select
from tests.unit.auth.conftest import UserFactory
from tests.unit.blog.conftest import BlogCategoryFactory, BlogPostFactory, BlogTagFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from modules.blog.domain.value_objects.blog_post_tag_link import BlogPostTagLink
from modules.blog.infrastructure.database.blog_join_models import BlogPostTagModel
from modules.blog.infrastructure.database.blog_tag_model import BlogTagModel
from modules.blog.infrastructure.repositories.sqlalchemy_blog_category_repository import (  # noqa: E501
    SqlAlchemyBlogCategoryRepository,
)
from modules.blog.infrastructure.repositories.sqlalchemy_blog_post_repository import (
    SqlAlchemyBlogPostRepository,
)
from modules.blog.infrastructure.repositories.sqlalchemy_blog_tag_repository import (
    SqlAlchemyBlogTagRepository,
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


async def _seed_category(session_factory, *, user_id: UUID) -> UUID:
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
async def test_delete_blog_tag_cascades_post_tag_links(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory, email="tag-delete@example.com")
    category_id = await _seed_category(session_factory, user_id=user_id)
    tag = BlogTagFactory.create(
        id=uuid7(),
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
    )

    async with session_factory() as session:
        await SqlAlchemyBlogTagRepository(session).save(tag)
        await SqlAlchemyBlogPostRepository(session).save(post)
        await session.commit()

    async with session_factory() as session:
        repository = SqlAlchemyBlogTagRepository(session)
        await repository.delete(tag.id)
        await session.commit()

    async with session_factory() as session:
        tag_count = await session.scalar(
            select(func.count()).select_from(BlogTagModel).where(BlogTagModel.id == tag.id)
        )
        link_count = await session.scalar(
            select(func.count())
            .select_from(BlogPostTagModel)
            .where(BlogPostTagModel.tag_id == tag.id)
        )
        loaded_post = await SqlAlchemyBlogPostRepository(session).get_by_id(post.id)

    assert tag_count == 0
    assert link_count == 0
    assert loaded_post is not None
    assert loaded_post.tags == []
