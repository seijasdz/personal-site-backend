from taskiq.abc.broker import AsyncBroker

from core.background.job_registry import JobRegistry
from infra.background.jobs.register_foundation_jobs import register_foundation_jobs
from infra.background.taskiq.taskiq_job_binder import TaskiqJobBinder
from infra.taskiq import create_taskiq_broker
from modules.scheduled_publication.infrastructure.jobs.register_publication_jobs import (
    register_publication_jobs,
)


def create_taskiq_worker_broker() -> AsyncBroker:
    broker = create_taskiq_broker()
    registry = JobRegistry()
    register_foundation_jobs(registry)
    register_publication_jobs(registry)
    binder = TaskiqJobBinder(broker=broker, registry=registry)
    binder.bind_all()
    return broker
