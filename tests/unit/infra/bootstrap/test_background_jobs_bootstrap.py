from core.config import clear_settings_cache
from infra.background.noop.noop_background_job_provider import NoOpBackgroundJobProvider
from infra.background.taskiq.taskiq_background_job_provider import (
    TaskiqBackgroundJobProvider,
)
from infra.bootstrap.background_jobs import (
    bootstrap_background_jobs,
    clear_background_jobs_cache,
    get_background_job_provider,
    get_job_registry,
    is_background_jobs_enabled,
)
from modules.scheduled_publication.application.contracts.publication_job_names import (
    PUBLICATION_JOB_NAMES,
)


def test_bootstrap_background_jobs_disabled_mode_uses_noop(monkeypatch) -> None:
    monkeypatch.setenv("BACKGROUND_JOBS_ENABLED", "false")
    clear_settings_cache()
    clear_background_jobs_cache()

    bootstrap_background_jobs()

    assert isinstance(get_background_job_provider(), NoOpBackgroundJobProvider)
    assert is_background_jobs_enabled() is False
    assert get_job_registry().is_registered("foundation.ping") is True

    clear_background_jobs_cache()
    clear_settings_cache()


def test_bootstrap_background_jobs_enabled_mode_uses_taskiq(monkeypatch) -> None:
    monkeypatch.setenv("BACKGROUND_JOBS_ENABLED", "true")
    clear_settings_cache()
    clear_background_jobs_cache()

    bootstrap_background_jobs()

    assert isinstance(get_background_job_provider(), TaskiqBackgroundJobProvider)
    assert is_background_jobs_enabled() is True
    registered_jobs = get_job_registry().list_job_names()
    assert registered_jobs == sorted(["foundation.ping", *PUBLICATION_JOB_NAMES])

    clear_background_jobs_cache()
    clear_settings_cache()
