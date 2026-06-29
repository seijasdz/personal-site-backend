import shutil
from pathlib import Path

import pytest

from tests.helpers.security import get_test_jwt_key_paths

pytest_plugins = ["tests.integration.infra.storage.conftest"]

VALID_DATABASE_URL = "postgresql+asyncpg://user:password@localhost:5432/cmd_portfolio"
VALID_STORAGE_ENDPOINT = "http://localhost:9000"
VALID_STORAGE_BUCKET = "cmd-portfolio"
VALID_STORAGE_ACCESS_KEY = "minioadmin"
VALID_STORAGE_SECRET_KEY = "minioadmin"
VALID_CORS_ALLOWED_ORIGINS = "http://localhost:3000"


def docker_available() -> bool:
    if shutil.which("docker") is None:
        return False
    try:
        import docker

        client = docker.from_env()
        client.ping()
        return True
    except Exception:
        return False


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    if docker_available():
        return

    skip_marker = pytest.mark.skip(reason="Docker is required for integration tests")
    for item in items:
        if "tests/integration" in Path(str(item.path)).as_posix():
            item.add_marker(skip_marker)


@pytest.fixture(autouse=True)
def set_required_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    signing_key_path, verifying_key_path = get_test_jwt_key_paths()
    monkeypatch.setenv("DATABASE_URL", VALID_DATABASE_URL)
    monkeypatch.setenv("JWT_SIGNING_KEY_PATH", str(signing_key_path))
    monkeypatch.setenv("JWT_VERIFYING_KEY_PATH", str(verifying_key_path))
    monkeypatch.setenv("STORAGE_ENDPOINT", VALID_STORAGE_ENDPOINT)
    monkeypatch.setenv("STORAGE_BUCKET", VALID_STORAGE_BUCKET)
    monkeypatch.setenv("STORAGE_ACCESS_KEY", VALID_STORAGE_ACCESS_KEY)
    monkeypatch.setenv("STORAGE_SECRET_KEY", VALID_STORAGE_SECRET_KEY)
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", VALID_CORS_ALLOWED_ORIGINS)
