from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.blog.infrastructure.database.blog_post_model import BlogPostModel
from modules.scheduled_publication.domain.enums.scheduled_content_type import (
    ScheduledContentType,
)
from modules.scheduled_publication.domain.read_models.due_scheduled_content_item import (  # noqa: E501
    DueScheduledContentItem,
)
from modules.scheduled_publication.domain.repositories.due_scheduled_content_read_repositories import (  # noqa: E501
    DueScheduledBlogPostReadRepository,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyDueScheduledBlogPostReadRepository(DueScheduledBlogPostReadRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_due_for_publication(
        self,
        *,
        reference_time,
        limit: int,
    ) -> list[DueScheduledContentItem]:
        statement = (
            select(BlogPostModel.id, BlogPostModel.updated_by)
            .where(
                BlogPostModel.publication_status == PublicationStatus.DRAFT,
                BlogPostModel.publish_at.is_not(None),
                BlogPostModel.publish_at <= reference_time,
                BlogPostModel.deleted_at.is_(None),
            )
            .order_by(BlogPostModel.publish_at)
            .limit(limit)
        )
        result = await self._session.execute(statement)
        return [
            DueScheduledContentItem(
                content_id=row.id,
                actor_id=row.updated_by,
                content_type=ScheduledContentType.BLOG,
            )
            for row in result.all()
        ]


DueScheduledBlogPostReadRepositoryFactory = Callable[
    [AsyncSession],
    DueScheduledBlogPostReadRepository,
]
