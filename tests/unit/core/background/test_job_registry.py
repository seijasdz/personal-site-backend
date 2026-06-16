import pytest

from core.background.exceptions import (
    BackgroundJobAlreadyRegisteredError,
    BackgroundJobNotFoundError,
)
from core.background.job_registry import JobRegistry
from core.background.types import BackgroundJobEnvelope


async def _sample_handler(envelope: BackgroundJobEnvelope) -> None:
    _ = envelope


@pytest.mark.asyncio
async def test_job_registry_registers_and_executes_handler() -> None:
    registry = JobRegistry()
    registry.register("foundation.ping", _sample_handler)

    handler = registry.get("foundation.ping")
    envelope = BackgroundJobEnvelope(
        job_name="foundation.ping",
        data={"message": "ok"},
    )
    await handler(envelope)

    assert registry.is_registered("foundation.ping") is True
    assert registry.list_job_names() == ["foundation.ping"]


def test_job_registry_rejects_duplicate_registration() -> None:
    registry = JobRegistry()
    registry.register("foundation.ping", _sample_handler)

    with pytest.raises(BackgroundJobAlreadyRegisteredError):
        registry.register("foundation.ping", _sample_handler)


def test_job_registry_raises_for_unknown_job() -> None:
    registry = JobRegistry()

    with pytest.raises(BackgroundJobNotFoundError):
        registry.get("missing.job")
