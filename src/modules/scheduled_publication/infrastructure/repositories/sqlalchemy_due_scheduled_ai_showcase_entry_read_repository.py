from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.ai.infrastructure.database.ai_showcase_models import AiShowcaseEntryModel
from modules.scheduled_publication.domain.enums.scheduled_content_type import (
    ScheduledContentType,
)
from modules.scheduled_publication.domain.read_models.due_scheduled_content_item import (  # noqa: E501
    DueScheduledContentItem,
)
from modules.scheduled_publication.domain.repositories.due_scheduled_content_read_repositories import (  # noqa: E501
    DueScheduledAiShowcaseEntryReadRepository,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyDueScheduledAiShowcaseEntryReadRepository(
    DueScheduledAiShowcaseEntryReadRepository,
):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_due_for_publication(
        self,
        *,
        reference_time,
        limit: int,
    ) -> list[DueScheduledContentItem]:
        statement = (
            select(AiShowcaseEntryModel.id, AiShowcaseEntryModel.updated_by)
            .where(
                AiShowcaseEntryModel.publication_status == PublicationStatus.DRAFT,
                AiShowcaseEntryModel.publish_at.is_not(None),
                AiShowcaseEntryModel.publish_at <= reference_time,
                AiShowcaseEntryModel.deleted_at.is_(None),
            )
            .order_by(AiShowcaseEntryModel.publish_at)
            .limit(limit)
        )
        result = await self._session.execute(statement)
        return [
            DueScheduledContentItem(
                content_id=row.id,
                actor_id=row.updated_by,
                content_type=ScheduledContentType.AI_SHOWCASE,
            )
            for row in result.all()
        ]


DueScheduledAiShowcaseEntryReadRepositoryFactory = Callable[
    [AsyncSession],
    DueScheduledAiShowcaseEntryReadRepository,
]
