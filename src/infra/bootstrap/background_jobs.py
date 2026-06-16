from functools import lru_cache

from taskiq.schedule_sources import LabelScheduleSource

from core.background.job_registry import JobRegistry
from core.background.ports.background_job_provider import BackgroundJobProvider
from core.config import Settings, load_settings
from infra.background.jobs.register_foundation_jobs import register_foundation_jobs
from modules.scheduled_publication.infrastructure.jobs.register_publication_jobs import (
    register_publication_jobs,
)
from infra.background.noop.noop_background_job_provider import NoOpBackgroundJobProvider
from infra.background.taskiq.taskiq_background_job_provider import (
    TaskiqBackgroundJobProvider,
)
from infra.background.taskiq.taskiq_job_binder import TaskiqJobBinder
from infra.taskiq import create_taskiq_broker


@lru_cache
def get_job_registry() -> JobRegistry:
    registry = JobRegistry()
    register_foundation_jobs(registry)
    register_publication_jobs(registry)
    return registry


@lru_cache
def get_taskiq_broker():
    return create_taskiq_broker()


@lru_cache
def get_taskiq_job_binder() -> TaskiqJobBinder:
    binder = TaskiqJobBinder(
        broker=get_taskiq_broker(),
        registry=get_job_registry(),
    )
    binder.bind_all()
    return binder


@lru_cache
def get_background_job_provider() -> BackgroundJobProvider:
    settings = load_settings()
    if not settings.background_jobs_enabled:
        return NoOpBackgroundJobProvider()

    broker = get_taskiq_broker()
    binder = get_taskiq_job_binder()
    schedule_source = LabelScheduleSource(broker)
    return TaskiqBackgroundJobProvider(
        broker=broker,
        binder=binder,
        schedule_source=schedule_source,
    )


def bootstrap_background_jobs(settings: Settings | None = None) -> None:
    resolved_settings = settings or load_settings()
    if not resolved_settings.background_jobs_enabled:
        get_background_job_provider()
        return

    get_job_registry()
    get_taskiq_broker()
    get_taskiq_job_binder()
    get_background_job_provider()


def is_background_jobs_enabled(settings: Settings | None = None) -> bool:
    resolved_settings = settings or load_settings()
    return resolved_settings.background_jobs_enabled


def clear_background_jobs_cache() -> None:
    get_job_registry.cache_clear()
    get_taskiq_broker.cache_clear()
    get_taskiq_job_binder.cache_clear()
    get_background_job_provider.cache_clear()
