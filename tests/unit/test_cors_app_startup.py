from starlette.middleware.cors import CORSMiddleware

from main import create_app
from tests.helpers.settings import VALID_CORS_ALLOWED_ORIGINS


def _cors_middleware_kwargs(app) -> dict[str, object]:
    for middleware in app.user_middleware:
        if middleware.cls is CORSMiddleware:
            return middleware.kwargs
    raise AssertionError("CORSMiddleware not registered")


def test_create_app_uses_cors_allowed_origins_from_settings(monkeypatch) -> None:
    production_origins = (
        "https://portfolio.seijasdz.com,https://admin.seijasdz.com"
    )
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", production_origins)
    from core.config import clear_settings_cache

    clear_settings_cache()

    app = create_app()
    cors_kwargs = _cors_middleware_kwargs(app)

    assert cors_kwargs["allow_origins"] == [
        "https://portfolio.seijasdz.com",
        "https://admin.seijasdz.com",
    ]

    clear_settings_cache()


def test_create_app_uses_local_cors_allowed_origins_from_settings(
    monkeypatch,
) -> None:
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", VALID_CORS_ALLOWED_ORIGINS)
    from core.config import clear_settings_cache

    clear_settings_cache()

    app = create_app()
    cors_kwargs = _cors_middleware_kwargs(app)

    assert cors_kwargs["allow_origins"] == ["http://localhost:3000"]

    clear_settings_cache()
