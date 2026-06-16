from main import create_app
from tests.helpers.settings import make_test_settings


def test_create_app_boots_with_observability_disabled(monkeypatch) -> None:
    monkeypatch.setenv("OBSERVABILITY_DISABLED", "true")
    from core.config import clear_settings_cache

    clear_settings_cache()

    app = create_app()

    assert app.title == "CMD Portfolio Backend"

    clear_settings_cache()


def test_create_app_boots_with_observability_enabled(monkeypatch) -> None:
    monkeypatch.setenv("OBSERVABILITY_DISABLED", "false")
    monkeypatch.setenv("PERFORMANCE_MONITORING_ENABLED", "true")
    from core.config import clear_settings_cache

    clear_settings_cache()

    app = create_app()

    assert app.title == "CMD Portfolio Backend"

    clear_settings_cache()
