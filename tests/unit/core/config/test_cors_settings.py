import pytest
from pydantic import ValidationError

from core.config import Settings
from tests.helpers.settings import (
    VALID_CORS_ALLOWED_ORIGINS,
    load_test_settings,
    make_test_settings,
)


def test_cors_allowed_origins_load_from_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        "https://portfolio.example.com,https://admin.example.com",
    )

    settings = load_test_settings()

    assert settings.cors_allowed_origins == [
        "https://portfolio.example.com",
        "https://admin.example.com",
    ]


def test_cors_allowed_origins_accepts_single_origin() -> None:
    settings = make_test_settings(
        cors_allowed_origins=VALID_CORS_ALLOWED_ORIGINS,
    )

    assert settings.cors_allowed_origins == ["http://localhost:3000"]


def test_empty_cors_allowed_origins_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(cors_allowed_origins="")


def test_cors_allowed_origins_with_only_commas_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(cors_allowed_origins=",,,")


def test_invalid_cors_allowed_origin_scheme_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(cors_allowed_origins="ftp://localhost:3000")


def test_cors_allowed_origin_with_path_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(cors_allowed_origins="http://localhost:3000/admin")


def test_settings_require_cors_allowed_origins(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("CORS_ALLOWED_ORIGINS", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # pyright: ignore[reportCallIssue]
