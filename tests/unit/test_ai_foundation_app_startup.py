from main import create_app


def test_create_app_boots_with_ai_disabled(monkeypatch) -> None:
    monkeypatch.setenv("AI_MODE", "disabled")
    monkeypatch.setenv("OBSERVABILITY_DISABLED", "true")
    from core.config import clear_settings_cache
    from infra.bootstrap.ai_foundation import clear_ai_foundation_cache

    clear_settings_cache()
    clear_ai_foundation_cache()

    app = create_app()

    assert app.title == "CMD Portfolio Backend"

    clear_ai_foundation_cache()
    clear_settings_cache()


def test_create_app_boots_with_ai_mock_mode(monkeypatch) -> None:
    monkeypatch.setenv("AI_MODE", "mock")
    monkeypatch.setenv("OBSERVABILITY_DISABLED", "true")
    from core.config import clear_settings_cache
    from infra.bootstrap.ai_foundation import clear_ai_foundation_cache

    clear_settings_cache()
    clear_ai_foundation_cache()

    app = create_app()

    assert app.title == "CMD Portfolio Backend"

    clear_ai_foundation_cache()
    clear_settings_cache()


def test_create_app_boots_with_ai_local_mode_without_api_keys(monkeypatch) -> None:
    monkeypatch.setenv("AI_MODE", "local")
    monkeypatch.setenv("OBSERVABILITY_DISABLED", "true")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    from core.config import clear_settings_cache
    from infra.bootstrap.ai_foundation import clear_ai_foundation_cache

    clear_settings_cache()
    clear_ai_foundation_cache()

    app = create_app()

    assert app.title == "CMD Portfolio Backend"

    clear_ai_foundation_cache()
    clear_settings_cache()
