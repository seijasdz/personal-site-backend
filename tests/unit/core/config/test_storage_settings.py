import pytest
from pydantic import ValidationError

from core.config import Settings
from tests.helpers.settings import (
    VALID_STORAGE_ACCESS_KEY,
    VALID_STORAGE_BUCKET,
    VALID_STORAGE_ENDPOINT,
    VALID_STORAGE_SECRET_KEY,
    load_test_settings,
    make_test_settings,
)


def test_storage_settings_load_from_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("STORAGE_ENDPOINT", VALID_STORAGE_ENDPOINT)
    monkeypatch.setenv("STORAGE_BUCKET", VALID_STORAGE_BUCKET)
    monkeypatch.setenv("STORAGE_ACCESS_KEY", VALID_STORAGE_ACCESS_KEY)
    monkeypatch.setenv("STORAGE_SECRET_KEY", VALID_STORAGE_SECRET_KEY)

    settings = load_test_settings()

    assert settings.storage_endpoint == VALID_STORAGE_ENDPOINT
    assert settings.storage_bucket == VALID_STORAGE_BUCKET
    assert settings.storage_access_key == VALID_STORAGE_ACCESS_KEY
    assert (
        settings.storage_secret_key.get_secret_value() == VALID_STORAGE_SECRET_KEY
    )


def test_empty_storage_endpoint_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(storage_endpoint="")


def test_invalid_storage_endpoint_scheme_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(storage_endpoint="ftp://localhost:9000")


def test_empty_storage_bucket_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(storage_bucket="")


def test_invalid_storage_bucket_name_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(storage_bucket="Invalid_Bucket")


def test_empty_storage_access_key_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(storage_access_key="")


def test_empty_storage_secret_key_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(storage_secret_key="")


def test_settings_require_storage_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("STORAGE_ENDPOINT", raising=False)
    monkeypatch.delenv("STORAGE_BUCKET", raising=False)
    monkeypatch.delenv("STORAGE_ACCESS_KEY", raising=False)
    monkeypatch.delenv("STORAGE_SECRET_KEY", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # pyright: ignore[reportCallIssue]
