from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from taskiq.abc.broker import AsyncBroker
from taskiq.decor import AsyncTaskiqDecoratedTask
from taskiq.schedule_sources import LabelScheduleSource

from core.background.exceptions import BackgroundJobNotFoundError
from core.background.ports.background_job_provider import BackgroundJobProvider
from core.background.types import JobEnqueueResult, JobPayload, JobScheduleResult
from infra.background.taskiq.taskiq_job_binder import TaskiqJobBinder


class TaskiqBackgroundJobProvider(BackgroundJobProvider):
    def __init__(
        self,
        *,
        broker: AsyncBroker,
        binder: TaskiqJobBinder,
        schedule_source: LabelScheduleSource,
    ) -> None:
        self._broker = broker
        self._binder = binder
        self._schedule_source = schedule_source

    async def enqueue(
        self,
        job_name: str,
        *,
        payload: JobPayload,
    ) -> JobEnqueueResult:
        task = self._resolve_task(job_name)
        task_result = await task.kiq(**payload.to_kwargs())
        job_id = _extract_task_id(task_result)
        return JobEnqueueResult(job_id=job_id, job_name=job_name)

    async def schedule(
        self,
        job_name: str,
        *,
        run_at: datetime,
        payload: JobPayload,
    ) -> JobScheduleResult:
        task = self._resolve_task(job_name)
        resolved_run_at = (
            run_at if run_at.tzinfo is not None else run_at.replace(tzinfo=UTC)
        )
        schedule = await task.schedule_by_time(
            self._schedule_source,
            resolved_run_at,
            **payload.to_kwargs(),
        )
        schedule_id = _extract_schedule_id(schedule)
        return JobScheduleResult(
            schedule_id=schedule_id,
            job_name=job_name,
            run_at=resolved_run_at,
        )

    async def health_check(self) -> bool:
        if not self._binder.list_bound_job_names():
            return False
        return True

    def _resolve_task(
        self,
        job_name: str,
    ) -> AsyncTaskiqDecoratedTask[Any, Any]:
        if not self._binder.list_bound_job_names():
            self._binder.bind_all()
        try:
            return self._binder.get_task(job_name)
        except BackgroundJobNotFoundError:
            self._binder.bind_job(job_name)
            return self._binder.get_task(job_name)


def _extract_task_id(task_result: object) -> str:
    task_id = getattr(task_result, "task_id", None)
    if task_id is not None:
        return str(task_id)
    return str(uuid4())


def _extract_schedule_id(schedule: object) -> str:
    schedule_id = getattr(schedule, "schedule_id", None)
    if schedule_id is not None:
        return str(schedule_id)
    return str(uuid4())
