from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.blog.infrastructure.database.blog_join_models import (
    BlogPostRelatedPostModel,
    BlogPostTechnologyModel,
)
from modules.blog.infrastructure.database.blog_post_model import BlogPostModel
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.read_models.discovery_candidate import DiscoveryCandidate
from modules.search.domain.read_models.related_content_result import (
    RelatedContentResult,
)
from modules.search.domain.repositories.discovery_repositories import (
    BlogDiscoveryRepository,
)
from modules.search.infrastructure.repositories.discovery_mapping import (
    manual_related_result,
    map_candidate_row,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyBlogDiscoveryRepository(BlogDiscoveryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_manual_related_posts(
        self,
        blog_post_id,
        *,
        limit: int,
    ) -> list[RelatedContentResult]:
        statement = (
            select(
                BlogPostModel.id,
                BlogPostModel.title,
                BlogPostModel.slug,
                BlogPostModel.cover_media_id,
                BlogPostRelatedPostModel.display_order,
            )
            .join(
                BlogPostRelatedPostModel,
                BlogPostRelatedPostModel.related_post_id == BlogPostModel.id,
            )
            .where(
                BlogPostRelatedPostModel.blog_post_id == blog_post_id,
                BlogPostModel.publication_status == PublicationStatus.PUBLISHED,
                BlogPostModel.deleted_at.is_(None),
            )
            .order_by(BlogPostRelatedPostModel.display_order.asc())
            .limit(limit)
        )
        rows = (await self._session.execute(statement)).all()
        return [
            manual_related_result(
                content_type=SearchContentType.BLOG,
                item_id=row.id,
                title=row.title,
                slug=row.slug,
                cover_media_id=row.cover_media_id,
                display_order=row.display_order,
            )
            for row in rows
        ]

    async def get_similar_post_candidates(
        self,
        blog_post_id,
        *,
        limit: int,
    ) -> list[DiscoveryCandidate]:
        source_technologies = (
            select(BlogPostTechnologyModel.technology_id)
            .where(BlogPostTechnologyModel.blog_post_id == blog_post_id)
            .subquery()
        )
        overlap_count = func.count(BlogPostTechnologyModel.technology_id).label(
            "shared_technology_count"
        )
        statement = (
            select(
                BlogPostModel.id,
                BlogPostModel.title,
                BlogPostModel.slug,
                BlogPostModel.cover_media_id,
                BlogPostModel.is_featured,
                BlogPostModel.updated_at,
                overlap_count,
            )
            .join(
                BlogPostTechnologyModel,
                BlogPostTechnologyModel.blog_post_id == BlogPostModel.id,
            )
            .where(
                BlogPostModel.id != blog_post_id,
                BlogPostModel.publication_status == PublicationStatus.PUBLISHED,
                BlogPostModel.deleted_at.is_(None),
                BlogPostTechnologyModel.technology_id.in_(select(source_technologies)),
            )
            .group_by(
                BlogPostModel.id,
                BlogPostModel.title,
                BlogPostModel.slug,
                BlogPostModel.cover_media_id,
                BlogPostModel.is_featured,
                BlogPostModel.updated_at,
            )
            .order_by(overlap_count.desc(), BlogPostModel.updated_at.desc())
            .limit(limit)
        )
        rows = (await self._session.execute(statement)).all()
        return [
            map_candidate_row(row, content_type=SearchContentType.BLOG) for row in rows
        ]
