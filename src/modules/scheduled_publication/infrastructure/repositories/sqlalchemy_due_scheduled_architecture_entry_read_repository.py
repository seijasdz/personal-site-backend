from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.architecture.infrastructure.database.architecture_models import (
    ArchitectureEntryModel,
)
from modules.scheduled_publication.domain.enums.scheduled_content_type import (
    ScheduledContentType,
)
from modules.scheduled_publication.domain.read_models.due_scheduled_content_item import (  # noqa: E501
    DueScheduledContentItem,
)
from modules.scheduled_publication.domain.repositories.due_scheduled_content_read_repositories import (  # noqa: E501
    DueScheduledArchitectureEntryReadRepository,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyDueScheduledArchitectureEntryReadRepository(
    DueScheduledArchitectureEntryReadRepository,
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
            select(ArchitectureEntryModel.id, ArchitectureEntryModel.updated_by)
            .where(
                ArchitectureEntryModel.publication_status == PublicationStatus.DRAFT,
                ArchitectureEntryModel.publish_at.is_not(None),
                ArchitectureEntryModel.publish_at <= reference_time,
                ArchitectureEntryModel.deleted_at.is_(None),
            )
            .order_by(ArchitectureEntryModel.publish_at)
            .limit(limit)
        )
        result = await self._session.execute(statement)
        return [
            DueScheduledContentItem(
                content_id=row.id,
                actor_id=row.updated_by,
                content_type=ScheduledContentType.ARCHITECTURE,
            )
            for row in result.all()
        ]


DueScheduledArchitectureEntryReadRepositoryFactory = Callable[
    [AsyncSession],
    DueScheduledArchitectureEntryReadRepository,
]
