from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.blog.domain.read_models.public_blog_post_read_models import (
    PublicBlogPostDetailReadModel,
    PublicBlogPostListFilters,
    PublicBlogPostListItemReadModel,
)
from modules.blog.domain.repositories.public_blog_post_read_repository import (
    PublicBlogPostReadRepository,
)
from modules.blog.infrastructure.database.blog_category_model import BlogCategoryModel
from modules.blog.infrastructure.database.blog_join_models import (
    BlogPostTagModel,
    BlogPostTechnologyModel,
)
from modules.blog.infrastructure.database.blog_post_model import BlogPostModel
from modules.blog.infrastructure.database.blog_tag_model import BlogTagModel
from modules.blog.infrastructure.repositories.public_blog_post_read_mapping import (
    map_detail_model,
    map_list_item_model,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyPublicBlogPostReadRepository(PublicBlogPostReadRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_published_by_slug(
        self,
        slug: str,
    ) -> PublicBlogPostDetailReadModel | None:
        statement = (
            select(BlogPostModel, BlogCategoryModel)
            .join(
                BlogCategoryModel,
                BlogCategoryModel.id == BlogPostModel.category_id,
            )
            .where(
                BlogPostModel.slug == slug,
                BlogPostModel.publication_status == PublicationStatus.PUBLISHED,
                BlogPostModel.deleted_at.is_(None),
            )
        )
        result = await self._session.execute(statement)
        row = result.one_or_none()
        if row is None:
            return None

        post_model, category_model = row
        tag_models = await self._load_tag_models(post_model.id)
        technology_models = await self._load_technology_models(post_model.id)
        return map_detail_model(
            post_model,
            category=category_model,
            tag_models=tag_models,
            technology_models=technology_models,
        )

    async def list_published(
        self,
        page_request: PageRequest,
        filters: PublicBlogPostListFilters,
    ) -> PaginatedResult[PublicBlogPostListItemReadModel]:
        conditions = [
            BlogPostModel.publication_status == PublicationStatus.PUBLISHED,
            BlogPostModel.deleted_at.is_(None),
        ]
        if filters.featured is not None:
            conditions.append(BlogPostModel.is_featured == filters.featured)
        if filters.category_slug is not None:
            conditions.append(BlogCategoryModel.slug == filters.category_slug)
        if filters.tag_slug is not None:
            conditions.append(BlogTagModel.slug == filters.tag_slug)

        base = select(BlogPostModel).join(
            BlogCategoryModel,
            BlogCategoryModel.id == BlogPostModel.category_id,
        )
        if filters.tag_slug is not None:
            base = base.join(
                BlogPostTagModel,
                BlogPostTagModel.blog_post_id == BlogPostModel.id,
            ).join(BlogTagModel, BlogTagModel.id == BlogPostTagModel.tag_id)

        count_statement = select(func.count()).select_from(
            base.where(*conditions).subquery()
        )
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(BlogPostModel, BlogCategoryModel)
            .join(
                BlogCategoryModel,
                BlogCategoryModel.id == BlogPostModel.category_id,
            )
        )
        if filters.tag_slug is not None:
            statement = statement.join(
                BlogPostTagModel,
                BlogPostTagModel.blog_post_id == BlogPostModel.id,
            ).join(BlogTagModel, BlogTagModel.id == BlogPostTagModel.tag_id)

        statement = (
            statement.where(*conditions)
            .order_by(BlogPostModel.created_at.desc(), BlogPostModel.title.asc())
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        rows = result.all()

        return PaginatedResult(
            items=[
                map_list_item_model(post_model, category=category_model)
                for post_model, category_model in rows
            ],
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def _load_tag_models(self, blog_post_id) -> list[BlogTagModel]:
        statement = (
            select(BlogTagModel)
            .join(BlogPostTagModel, BlogPostTagModel.tag_id == BlogTagModel.id)
            .where(BlogPostTagModel.blog_post_id == blog_post_id)
            .order_by(BlogTagModel.name.asc())
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def _load_technology_models(
        self,
        blog_post_id,
    ) -> list[BlogPostTechnologyModel]:
        statement = (
            select(BlogPostTechnologyModel)
            .where(BlogPostTechnologyModel.blog_post_id == blog_post_id)
            .order_by(BlogPostTechnologyModel.display_order.asc())
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())
