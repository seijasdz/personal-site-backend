from abc import ABC, abstractmethod
from datetime import datetime

from modules.scheduled_publication.domain.read_models.due_scheduled_content_item import (  # noqa: E501
    DueScheduledContentItem,
)


class DueScheduledBlogPostReadRepository(ABC):
    @abstractmethod
    async def list_due_for_publication(
        self,
        *,
        reference_time: datetime,
        limit: int,
    ) -> list[DueScheduledContentItem]: ...


class DueScheduledArchitectureEntryReadRepository(ABC):
    @abstractmethod
    async def list_due_for_publication(
        self,
        *,
        reference_time: datetime,
        limit: int,
    ) -> list[DueScheduledContentItem]: ...


class DueScheduledAiShowcaseEntryReadRepository(ABC):
    @abstractmethod
    async def list_due_for_publication(
        self,
        *,
        reference_time: datetime,
        limit: int,
    ) -> list[DueScheduledContentItem]: ...
