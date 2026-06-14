from modules.auth.infrastructure.providers.argon2_password_hasher import (
    Argon2idPasswordHasher,
)


def test_hash_and_verify_password() -> None:
    hasher = Argon2idPasswordHasher()
    password_hash = hasher.hash("secure-password")

    assert hasher.verify("secure-password", password_hash) is True


def test_verify_rejects_incorrect_password() -> None:
    hasher = Argon2idPasswordHasher()
    password_hash = hasher.hash("secure-password")

    assert hasher.verify("wrong-password", password_hash) is False


def test_hash_produces_distinct_values_for_same_password() -> None:
    hasher = Argon2idPasswordHasher()

    first = hasher.hash("secure-password")
    second = hasher.hash("secure-password")

    assert first.value != second.value
    assert hasher.verify("secure-password", first) is True
    assert hasher.verify("secure-password", second) is True
