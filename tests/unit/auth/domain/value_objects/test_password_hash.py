import pytest

from modules.auth.domain.exceptions.identity_errors import InvalidPasswordHashError
from modules.auth.domain.value_objects.password_hash import PasswordHash


def test_password_hash_accepts_non_empty_value() -> None:
    password_hash = PasswordHash("argon2id-hash")

    assert password_hash.value == "argon2id-hash"


def test_equal_password_hashes_are_equal() -> None:
    first = PasswordHash("argon2id-hash")
    second = PasswordHash("argon2id-hash")

    assert first == second


def test_password_hash_rejects_empty_value() -> None:
    with pytest.raises(InvalidPasswordHashError, match="must not be empty"):
        PasswordHash("")
