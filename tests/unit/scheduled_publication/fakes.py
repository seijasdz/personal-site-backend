from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from core.background.ports.background_job_provider import BackgroundJobProvider
from core.background.types import JobEnqueueResult, JobPayload, JobScheduleResult


@dataclass
class EnqueuedJob:
    job_name: str
    payload: JobPayload


@dataclass
class FakeBackgroundJobProvider(BackgroundJobProvider):
    enqueued: list[EnqueuedJob] = field(default_factory=list)

    async def enqueue(
        self,
        job_name: str,
        *,
        payload: JobPayload,
    ) -> JobEnqueueResult:
        self.enqueued.append(EnqueuedJob(job_name=job_name, payload=payload))
        return JobEnqueueResult(
            job_id=f"fake-{job_name}-{len(self.enqueued)}",
            job_name=job_name,
        )

    async def schedule(
        self,
        job_name: str,
        *,
        run_at: datetime,
        payload: JobPayload,
    ) -> JobScheduleResult:
        self.enqueued.append(EnqueuedJob(job_name=job_name, payload=payload))
        return JobScheduleResult(
            schedule_id=f"fake-schedule-{job_name}",
            job_name=job_name,
            run_at=run_at,
        )

    async def health_check(self) -> bool:
        return True
