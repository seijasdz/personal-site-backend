from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest
from taskiq_redis import ListQueueBroker

from core.background.job_registry import JobRegistry
from core.background.types import BackgroundJobEnvelope
from infra.background.jobs.foundation_ping_job import (
    FOUNDATION_PING_JOB_NAME,
    FoundationPingJobPayload,
)
from infra.background.taskiq.taskiq_background_job_provider import (
    TaskiqBackgroundJobProvider,
)
from infra.background.taskiq.taskiq_job_binder import TaskiqJobBinder


async def _ping_handler(envelope: BackgroundJobEnvelope) -> None:
    _ = envelope


@pytest.mark.asyncio
async def test_taskiq_job_binder_registers_and_executes_job() -> None:
    broker = ListQueueBroker(url="redis://localhost:6379/1")
    registry = JobRegistry()
    registry.register(FOUNDATION_PING_JOB_NAME, _ping_handler)
    binder = TaskiqJobBinder(broker=broker, registry=registry)

    binder.bind_all()

    task = binder.get_task(FOUNDATION_PING_JOB_NAME)
    task.kiq = AsyncMock(return_value=MagicMock(task_id="task-123"))
    result = await task.kiq(message="hello")

    assert FOUNDATION_PING_JOB_NAME in binder.list_bound_job_names()
    assert result.task_id == "task-123"


@pytest.mark.asyncio
async def test_taskiq_background_job_provider_enqueues_job() -> None:
    broker = MagicMock()
    binder = MagicMock()
    schedule_source = MagicMock()
    task = MagicMock()
    task.kiq = AsyncMock(return_value=MagicMock(task_id="task-123"))
    binder.list_bound_job_names.return_value = [FOUNDATION_PING_JOB_NAME]
    binder.get_task.return_value = task

    provider = TaskiqBackgroundJobProvider(
        broker=broker,
        binder=binder,
        schedule_source=schedule_source,
    )
    payload = FoundationPingJobPayload(message="hello")

    result = await provider.enqueue(FOUNDATION_PING_JOB_NAME, payload=payload)

    task.kiq.assert_awaited_once_with(message="hello")
    assert result.job_id == "task-123"
    assert result.job_name == FOUNDATION_PING_JOB_NAME


@pytest.mark.asyncio
async def test_taskiq_background_job_provider_schedules_job() -> None:
    broker = MagicMock()
    binder = MagicMock()
    schedule_source = MagicMock()
    task = MagicMock()
    task.schedule_by_time = AsyncMock(return_value=MagicMock(schedule_id="sched-456"))
    binder.list_bound_job_names.return_value = [FOUNDATION_PING_JOB_NAME]
    binder.get_task.return_value = task

    provider = TaskiqBackgroundJobProvider(
        broker=broker,
        binder=binder,
        schedule_source=schedule_source,
    )
    payload = FoundationPingJobPayload(message="hello")
    run_at = datetime(2026, 6, 15, 12, 0, tzinfo=UTC)

    result = await provider.schedule(
        FOUNDATION_PING_JOB_NAME,
        run_at=run_at,
        payload=payload,
    )

    task.schedule_by_time.assert_awaited_once_with(
        schedule_source,
        run_at,
        message="hello",
    )
    assert result.schedule_id == "sched-456"
    assert result.job_name == FOUNDATION_PING_JOB_NAME
    assert result.run_at == run_at
