from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.blog.domain.entities.blog_category import BlogCategory
from modules.blog.domain.exceptions.blog_errors import DuplicateBlogCategorySlugError
from modules.blog.domain.repositories.blog_category_repository import (
    BlogCategoryRepository,
)
from modules.blog.infrastructure.database.blog_category_model import BlogCategoryModel
from modules.blog.infrastructure.database.blog_post_model import BlogPostModel
from modules.blog.infrastructure.mappers.blog_category_mapper import BlogCategoryMapper


class SqlAlchemyBlogCategoryRepository(BlogCategoryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, category_id: UUID) -> BlogCategory | None:
        model = await self._session.get(BlogCategoryModel, category_id)
        if model is None:
            return None
        return BlogCategoryMapper.to_domain(model)

    async def get_by_slug(self, slug: str) -> BlogCategory | None:
        statement = select(BlogCategoryModel).where(BlogCategoryModel.slug == slug)
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return BlogCategoryMapper.to_domain(model)

    async def list_categories(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[BlogCategory]:
        count_statement = select(func.count()).select_from(BlogCategoryModel)
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(BlogCategoryModel)
            .order_by(BlogCategoryModel.name.asc())
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        items = [
            BlogCategoryMapper.to_domain(model) for model in result.scalars().all()
        ]

        return PaginatedResult(
            items=items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def save(self, category: BlogCategory) -> None:
        try:
            model = await self._session.get(BlogCategoryModel, category.id)
            if model is None:
                self._session.add(BlogCategoryMapper.to_model(category))
            else:
                BlogCategoryMapper.update_model(model, category)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error

    async def delete(self, category_id: UUID) -> None:
        model = await self._session.get(BlogCategoryModel, category_id)
        if model is not None:
            await self._session.execute(
                delete(BlogPostModel).where(BlogPostModel.category_id == category_id)
            )
            await self._session.delete(model)
            await self._session.flush()


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "blog_categories_slug" in message or "slug" in message:
        return DuplicateBlogCategorySlugError(
            "Blog category with the same slug already exists."
        )
    return DuplicateBlogCategorySlugError(
        "Blog category violates a uniqueness constraint."
    )
