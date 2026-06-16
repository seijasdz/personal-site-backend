from datetime import UTC, datetime

import pytest

from core.background.ports.background_job_provider import BackgroundJobProvider
from core.background.types import JobPayload
from infra.background.jobs.foundation_ping_job import FoundationPingJobPayload
from infra.background.noop.noop_background_job_provider import NoOpBackgroundJobProvider


@pytest.mark.asyncio
async def test_noop_background_job_provider_accepts_enqueue() -> None:
    provider: BackgroundJobProvider = NoOpBackgroundJobProvider()
    payload: JobPayload = FoundationPingJobPayload(message="hello")

    result = await provider.enqueue("foundation.ping", payload=payload)

    assert result.job_name == "foundation.ping"
    assert result.job_id == "noop-foundation.ping"
    assert result.status == "accepted"
    assert await provider.health_check() is True


@pytest.mark.asyncio
async def test_noop_background_job_provider_accepts_schedule() -> None:
    provider = NoOpBackgroundJobProvider()
    payload = FoundationPingJobPayload(message="hello")
    run_at = datetime(2026, 6, 15, 12, 0, tzinfo=UTC)

    result = await provider.schedule(
        "foundation.ping",
        run_at=run_at,
        payload=payload,
    )

    assert result.job_name == "foundation.ping"
    assert result.schedule_id == "noop-schedule-foundation.ping"
    assert result.run_at == run_at
    assert result.status == "scheduled"
