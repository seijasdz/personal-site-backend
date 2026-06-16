from main import create_app


def test_create_app_boots_with_background_jobs_disabled(monkeypatch) -> None:
    monkeypatch.setenv("BACKGROUND_JOBS_ENABLED", "false")
    monkeypatch.setenv("OBSERVABILITY_DISABLED", "true")
    monkeypatch.setenv("AI_MODE", "disabled")
    from core.config import clear_settings_cache
    from infra.bootstrap.background_jobs import clear_background_jobs_cache

    clear_settings_cache()
    clear_background_jobs_cache()

    app = create_app()

    assert app.title == "CMD Portfolio Backend"

    clear_background_jobs_cache()
    clear_settings_cache()


def test_create_app_boots_with_background_jobs_enabled(monkeypatch) -> None:
    monkeypatch.setenv("BACKGROUND_JOBS_ENABLED", "true")
    monkeypatch.setenv("OBSERVABILITY_DISABLED", "true")
    monkeypatch.setenv("AI_MODE", "disabled")
    from core.config import clear_settings_cache
    from infra.bootstrap.background_jobs import clear_background_jobs_cache

    clear_settings_cache()
    clear_background_jobs_cache()

    app = create_app()

    assert app.title == "CMD Portfolio Backend"

    clear_background_jobs_cache()
    clear_settings_cache()
