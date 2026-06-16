from abc import ABC, abstractmethod
from datetime import datetime

from core.background.types import JobEnqueueResult, JobPayload, JobScheduleResult


class BackgroundJobProvider(ABC):
    @abstractmethod
    async def enqueue(
        self,
        job_name: str,
        *,
        payload: JobPayload,
    ) -> JobEnqueueResult: ...

    @abstractmethod
    async def schedule(
        self,
        job_name: str,
        *,
        run_at: datetime,
        payload: JobPayload,
    ) -> JobScheduleResult: ...

    @abstractmethod
    async def health_check(self) -> bool: ...
