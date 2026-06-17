from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.blog.domain.entities.blog_tag import BlogTag
from modules.blog.domain.exceptions.blog_errors import DuplicateBlogTagSlugError
from modules.blog.domain.repositories.blog_tag_repository import BlogTagRepository
from modules.blog.infrastructure.database.blog_join_models import BlogPostTagModel
from modules.blog.infrastructure.database.blog_tag_model import BlogTagModel
from modules.blog.infrastructure.mappers.blog_tag_mapper import BlogTagMapper


class SqlAlchemyBlogTagRepository(BlogTagRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, tag_id: UUID) -> BlogTag | None:
        model = await self._session.get(BlogTagModel, tag_id)
        if model is None:
            return None
        return BlogTagMapper.to_domain(model)

    async def get_by_slug(self, slug: str) -> BlogTag | None:
        statement = select(BlogTagModel).where(BlogTagModel.slug == slug)
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return BlogTagMapper.to_domain(model)

    async def list_tags(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[BlogTag]:
        count_statement = select(func.count()).select_from(BlogTagModel)
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(BlogTagModel)
            .order_by(BlogTagModel.name.asc())
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        items = [BlogTagMapper.to_domain(model) for model in result.scalars().all()]

        return PaginatedResult(
            items=items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def save(self, tag: BlogTag) -> None:
        try:
            model = await self._session.get(BlogTagModel, tag.id)
            if model is None:
                self._session.add(BlogTagMapper.to_model(tag))
            else:
                BlogTagMapper.update_model(model, tag)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error

    async def delete(self, tag_id: UUID) -> None:
        model = await self._session.get(BlogTagModel, tag_id)
        if model is not None:
            await self._session.execute(
                delete(BlogPostTagModel).where(BlogPostTagModel.tag_id == tag_id)
            )
            await self._session.delete(model)
            await self._session.flush()


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "blog_tags_slug" in message or "slug" in message:
        return DuplicateBlogTagSlugError("Blog tag with the same slug already exists.")
    return DuplicateBlogTagSlugError("Blog tag violates a uniqueness constraint.")
