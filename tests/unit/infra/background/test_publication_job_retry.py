from datetime import UTC, datetime
from uuid import UUID

import pytest
from taskiq_redis import ListQueueBroker

from core.background.job_registry import JobRegistry
from core.background.types import BackgroundJobEnvelope
from infra.background.jobs.foundation_ping_job import FOUNDATION_PING_JOB_NAME
from infra.background.taskiq.publication_job_retry import (
    PUBLICATION_JOB_MAX_RETRIES,
    PUBLICATION_JOB_RETRY_DELAY_SECONDS,
    publication_job_retry_labels,
)
from infra.background.taskiq.taskiq_job_binder import TaskiqJobBinder
from modules.scheduled_publication.application.contracts.publication_job_names import (
    PUBLICATION_JOB_NAMES,
    PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME,
)


async def _sample_handler(envelope: BackgroundJobEnvelope) -> None:
    _ = envelope


def test_publication_job_retry_labels_apply_to_publication_jobs() -> None:
    for job_name in PUBLICATION_JOB_NAMES:
        labels = publication_job_retry_labels(job_name)
        assert labels == {
            "max_retries": PUBLICATION_JOB_MAX_RETRIES,
            "retry_delay": PUBLICATION_JOB_RETRY_DELAY_SECONDS,
        }


def test_publication_job_retry_labels_do_not_apply_to_foundation_jobs() -> None:
    assert publication_job_retry_labels(FOUNDATION_PING_JOB_NAME) == {}


def test_taskiq_job_binder_applies_retry_labels_to_publication_jobs() -> None:
    broker = ListQueueBroker(url="redis://localhost:6379/1")
    registry = JobRegistry()
    registry.register(PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME, _sample_handler)
    binder = TaskiqJobBinder(broker=broker, registry=registry)

    task = binder.bind_job(PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME)

    assert task.labels["max_retries"] == PUBLICATION_JOB_MAX_RETRIES
    assert task.labels["retry_delay"] == PUBLICATION_JOB_RETRY_DELAY_SECONDS


def test_taskiq_job_binder_does_not_apply_retry_labels_to_foundation_jobs() -> None:
    broker = ListQueueBroker(url="redis://localhost:6379/1")
    registry = JobRegistry()
    registry.register(FOUNDATION_PING_JOB_NAME, _sample_handler)
    binder = TaskiqJobBinder(broker=broker, registry=registry)

    task = binder.bind_job(FOUNDATION_PING_JOB_NAME)

    assert "max_retries" not in task.labels
    assert "retry_delay" not in task.labels
