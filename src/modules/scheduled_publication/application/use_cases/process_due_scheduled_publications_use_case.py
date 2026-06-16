from modules.scheduled_publication.application.services.scheduled_publication_service import (  # noqa: E501
    ScheduledPublicationService,
)
from modules.scheduled_publication.application.use_cases.publish_scheduled_content_use_cases import (  # noqa: E501
    ProcessDueScheduledPublicationsResult,
)


class ProcessDueScheduledPublicationsUseCase:
    def __init__(
        self,
        *,
        scheduled_publication_service: ScheduledPublicationService,
    ) -> None:
        self._scheduled_publication_service = scheduled_publication_service

    async def execute(self) -> ProcessDueScheduledPublicationsResult:
        enqueued_count = (
            await self._scheduled_publication_service.enqueue_due_publications()
        )
        return ProcessDueScheduledPublicationsResult(enqueued_count=enqueued_count)
