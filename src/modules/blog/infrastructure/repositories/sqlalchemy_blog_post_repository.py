from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.blog.domain.entities.blog_post import BlogPost
from modules.blog.domain.exceptions.blog_errors import (
    DuplicateBlogPostSlugError,
    InvalidBlogPostError,
)
from modules.blog.domain.repositories.blog_post_repository import BlogPostRepository
from modules.blog.infrastructure.database.blog_join_models import (
    BlogPostRelatedPostModel,
    BlogPostTagModel,
    BlogPostTechnologyModel,
)
from modules.blog.infrastructure.database.blog_post_model import BlogPostModel
from modules.blog.infrastructure.mappers.blog_post_mapper import BlogPostMapper


class SqlAlchemyBlogPostRepository(BlogPostRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, blog_post_id: UUID) -> BlogPost | None:
        statement = select(BlogPostModel).where(
            BlogPostModel.id == blog_post_id,
            BlogPostModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return await self._to_domain(model)

    async def get_by_slug(self, slug: str) -> BlogPost | None:
        statement = select(BlogPostModel).where(
            BlogPostModel.slug == slug,
            BlogPostModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return await self._to_domain(model)

    async def exists(self, blog_post_id: UUID) -> bool:
        statement = select(func.count()).select_from(BlogPostModel).where(
            BlogPostModel.id == blog_post_id,
            BlogPostModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        return int(result.scalar_one()) > 0

    async def list_blog_posts(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[BlogPost]:
        count_statement = (
            select(func.count())
            .select_from(BlogPostModel)
            .where(BlogPostModel.deleted_at.is_(None))
        )
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(BlogPostModel)
            .where(BlogPostModel.deleted_at.is_(None))
            .order_by(BlogPostModel.created_at.desc(), BlogPostModel.title.asc())
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        models = result.scalars().all()

        items: list[BlogPost] = []
        for model in models:
            items.append(await self._to_domain(model))

        return PaginatedResult(
            items=items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def save(self, blog_post: BlogPost) -> None:
        try:
            model = await self._session.get(BlogPostModel, blog_post.id)
            if model is None:
                self._session.add(BlogPostMapper.to_model(blog_post))
            else:
                BlogPostMapper.update_model(model, blog_post)
            await self._session.flush()

            await self._session.execute(
                delete(BlogPostTagModel).where(
                    BlogPostTagModel.blog_post_id == blog_post.id
                )
            )
            await self._session.execute(
                delete(BlogPostTechnologyModel).where(
                    BlogPostTechnologyModel.blog_post_id == blog_post.id
                )
            )
            await self._session.execute(
                delete(BlogPostRelatedPostModel).where(
                    BlogPostRelatedPostModel.blog_post_id == blog_post.id
                )
            )
            for tag_model in BlogPostMapper.to_tag_models(blog_post):
                self._session.add(tag_model)
            for technology_model in BlogPostMapper.to_technology_models(blog_post):
                self._session.add(technology_model)
            for related_model in BlogPostMapper.to_related_post_models(blog_post):
                self._session.add(related_model)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error

    async def _to_domain(self, model: BlogPostModel) -> BlogPost:
        tag_models = await self._load_tag_models(model.id)
        technology_models = await self._load_technology_models(model.id)
        related_post_models = await self._load_related_post_models(model.id)
        return BlogPostMapper.to_domain(
            model,
            tag_models=tag_models,
            technology_models=technology_models,
            related_post_models=related_post_models,
        )

    async def _load_tag_models(self, blog_post_id: UUID) -> list[BlogPostTagModel]:
        statement = select(BlogPostTagModel).where(
            BlogPostTagModel.blog_post_id == blog_post_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def _load_technology_models(
        self,
        blog_post_id: UUID,
    ) -> list[BlogPostTechnologyModel]:
        statement = select(BlogPostTechnologyModel).where(
            BlogPostTechnologyModel.blog_post_id == blog_post_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def _load_related_post_models(
        self,
        blog_post_id: UUID,
    ) -> list[BlogPostRelatedPostModel]:
        statement = select(BlogPostRelatedPostModel).where(
            BlogPostRelatedPostModel.blog_post_id == blog_post_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "blog_posts_slug" in message or "slug" in message:
        return DuplicateBlogPostSlugError(
            "Blog post with the same slug already exists."
        )
    return InvalidBlogPostError("Blog post violates a database constraint.")
