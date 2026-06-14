import pytest

from modules.auth.domain.exceptions.identity_errors import InvalidRefreshTokenHashError
from modules.auth.domain.value_objects.refresh_token_hash import RefreshTokenHash


def test_refresh_token_hash_accepts_non_empty_value() -> None:
    refresh_token_hash = RefreshTokenHash("hashed-refresh-token")

    assert refresh_token_hash.value == "hashed-refresh-token"


def test_equal_refresh_token_hashes_are_equal() -> None:
    first = RefreshTokenHash("hashed-refresh-token")
    second = RefreshTokenHash("hashed-refresh-token")

    assert first == second


def test_refresh_token_hash_rejects_empty_value() -> None:
    with pytest.raises(InvalidRefreshTokenHashError, match="must not be empty"):
        RefreshTokenHash("")
