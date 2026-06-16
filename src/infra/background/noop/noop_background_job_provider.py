from datetime import UTC, datetime

from core.background.ports.background_job_provider import BackgroundJobProvider
from core.background.types import JobEnqueueResult, JobPayload, JobScheduleResult


class NoOpBackgroundJobProvider(BackgroundJobProvider):
    async def enqueue(
        self,
        job_name: str,
        *,
        payload: JobPayload,
    ) -> JobEnqueueResult:
        _ = payload
        return JobEnqueueResult(
            job_id=f"noop-{job_name}",
            job_name=job_name,
            status="accepted",
        )

    async def schedule(
        self,
        job_name: str,
        *,
        run_at: datetime,
        payload: JobPayload,
    ) -> JobScheduleResult:
        _ = payload
        resolved_run_at = (
            run_at if run_at.tzinfo is not None else run_at.replace(tzinfo=UTC)
        )
        return JobScheduleResult(
            schedule_id=f"noop-schedule-{job_name}",
            job_name=job_name,
            run_at=resolved_run_at,
            status="scheduled",
        )

    async def health_check(self) -> bool:
        return True
