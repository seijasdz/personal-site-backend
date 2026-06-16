from core.background.job_registry import JobRegistry
from core.background.types import BackgroundJobEnvelope
from infra.background.jobs.foundation_ping_job import FOUNDATION_PING_JOB_NAME


async def handle_foundation_ping_job(envelope: BackgroundJobEnvelope) -> None:
    _ = envelope.data.get("message", "")


def register_foundation_jobs(registry: JobRegistry) -> None:
    registry.register(FOUNDATION_PING_JOB_NAME, handle_foundation_ping_job)
