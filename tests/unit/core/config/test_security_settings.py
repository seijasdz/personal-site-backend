import pytest
from pydantic import SecretStr, ValidationError

from core.security.ed25519_keys import Ed25519KeyLoader
from tests.helpers.security import get_test_jwt_key_paths, get_test_jwt_key_pems
from tests.helpers.settings import (
    clear_test_settings_cache,
    load_test_settings,
    make_test_settings,
    settings_without_env_file,
)

VALID_STORAGE_ENDPOINT = "http://localhost:9000"
VALID_STORAGE_BUCKET = "cmd-portfolio"
VALID_STORAGE_ACCESS_KEY = "minioadmin"
VALID_STORAGE_SECRET_KEY = "minioadmin"


def test_load_settings_includes_jwt_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    signing_key_path, verifying_key_path = get_test_jwt_key_paths()
    monkeypatch.setenv("JWT_SIGNING_KEY_PATH", str(signing_key_path))
    monkeypatch.setenv("JWT_VERIFYING_KEY_PATH", str(verifying_key_path))
    monkeypatch.delenv("JWT_SIGNING_KEY", raising=False)
    monkeypatch.delenv("JWT_VERIFYING_KEY", raising=False)

    settings = load_test_settings()

    assert settings.jwt_signing_key_path == signing_key_path
    assert settings.jwt_verifying_key_path == verifying_key_path
    assert settings.jwt_signing_key is None
    assert settings.jwt_verifying_key is None
    assert settings.jwt_access_token_ttl_seconds == 900
    assert settings.jwt_refresh_token_ttl_seconds == 604_800
    assert settings.jwt_issuer == "cmd-portfolio-backend"
    assert settings.jwt_audience == "cmd-portfolio-api"


def test_jwt_keys_load_from_pem_environment_variables(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    signing_pem, verifying_pem = get_test_jwt_key_pems()
    monkeypatch.setenv("JWT_SIGNING_KEY", signing_pem)
    monkeypatch.setenv("JWT_VERIFYING_KEY", verifying_pem)
    monkeypatch.delenv("JWT_SIGNING_KEY_PATH", raising=False)
    monkeypatch.delenv("JWT_VERIFYING_KEY_PATH", raising=False)
    clear_test_settings_cache()

    settings = load_test_settings()

    assert settings.jwt_signing_key is not None
    assert settings.jwt_verifying_key is not None
    assert settings.jwt_signing_key_path is None
    assert settings.jwt_verifying_key_path is None


def test_pem_environment_variables_take_precedence_over_paths(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    signing_pem, verifying_pem = get_test_jwt_key_pems()
    invalid_path = tmp_path / "missing.pem"
    monkeypatch.setenv("JWT_SIGNING_KEY", signing_pem)
    monkeypatch.setenv("JWT_VERIFYING_KEY", verifying_pem)
    monkeypatch.setenv("JWT_SIGNING_KEY_PATH", str(invalid_path))
    monkeypatch.setenv("JWT_VERIFYING_KEY_PATH", str(invalid_path))
    clear_test_settings_cache()

    settings = load_test_settings()

    assert settings.jwt_signing_key is not None
    Ed25519KeyLoader.load_from_settings(settings)


def test_jwt_key_paths_must_exist(tmp_path) -> None:
    missing = tmp_path / "missing.pem"

    with pytest.raises(ValidationError):
        make_test_settings(jwt_signing_key_path=missing)


def test_invalid_jwt_signing_key_pem_is_rejected() -> None:
    _, verifying_pem = get_test_jwt_key_pems()

    with pytest.raises(ValidationError):
        make_test_settings(
            jwt_signing_key="not-a-key",
            jwt_verifying_key=verifying_pem,
            jwt_signing_key_path=None,
            jwt_verifying_key_path=None,
        )


def test_mismatched_jwt_pem_keys_are_rejected() -> None:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519

    signing_pem, _ = get_test_jwt_key_pems()
    other_private = ed25519.Ed25519PrivateKey.generate()
    mismatched_verifying_pem = other_private.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()

    with pytest.raises(ValidationError):
        make_test_settings(
            jwt_signing_key=signing_pem,
            jwt_verifying_key=mismatched_verifying_pem,
            jwt_signing_key_path=None,
            jwt_verifying_key_path=None,
        )


def test_only_one_jwt_pem_environment_variable_is_rejected() -> None:
    signing_pem, _ = get_test_jwt_key_pems()

    with pytest.raises(ValidationError):
        make_test_settings(
            jwt_signing_key=signing_pem,
            jwt_verifying_key=None,
            jwt_signing_key_path=None,
            jwt_verifying_key_path=None,
        )


def test_jwt_access_token_ttl_must_be_positive() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(jwt_access_token_ttl_seconds=0)


def test_jwt_refresh_token_ttl_must_be_positive() -> None:
    with pytest.raises(ValidationError):
        make_test_settings(jwt_refresh_token_ttl_seconds=-1)


def test_jwt_settings_from_environment_variables(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    signing_key_path, verifying_key_path = get_test_jwt_key_paths()
    monkeypatch.setenv("JWT_SIGNING_KEY_PATH", str(signing_key_path))
    monkeypatch.setenv("JWT_VERIFYING_KEY_PATH", str(verifying_key_path))
    monkeypatch.delenv("JWT_SIGNING_KEY", raising=False)
    monkeypatch.delenv("JWT_VERIFYING_KEY", raising=False)
    monkeypatch.setenv("JWT_ACCESS_TOKEN_TTL_SECONDS", "1200")
    monkeypatch.setenv("JWT_REFRESH_TOKEN_TTL_SECONDS", "3600")
    monkeypatch.setenv("JWT_ISSUER", "test-issuer")
    monkeypatch.setenv("JWT_AUDIENCE", "test-audience")
    clear_test_settings_cache()

    settings = load_test_settings()

    assert settings.jwt_access_token_ttl_seconds == 1200
    assert settings.jwt_refresh_token_ttl_seconds == 3600
    assert settings.jwt_issuer == "test-issuer"
    assert settings.jwt_audience == "test-audience"


def test_settings_require_jwt_key_configuration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("JWT_SIGNING_KEY", raising=False)
    monkeypatch.delenv("JWT_VERIFYING_KEY", raising=False)
    monkeypatch.delenv("JWT_SIGNING_KEY_PATH", raising=False)
    monkeypatch.delenv("JWT_VERIFYING_KEY_PATH", raising=False)

    with pytest.raises(ValidationError) as exc_info:
        settings_without_env_file(
            database_url=SecretStr(
                "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
            ),
            cors_allowed_origins=["http://localhost:3000"],
            storage_endpoint=VALID_STORAGE_ENDPOINT,
            storage_bucket=VALID_STORAGE_BUCKET,
            storage_access_key=VALID_STORAGE_ACCESS_KEY,
            storage_secret_key=SecretStr(VALID_STORAGE_SECRET_KEY),
        )

    assert any(
        "JWT keys must be configured" in str(error.get("msg", ""))
        for error in exc_info.value.errors()
    )
