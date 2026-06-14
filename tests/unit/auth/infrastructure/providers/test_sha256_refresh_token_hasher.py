from modules.auth.infrastructure.providers.sha256_refresh_token_hasher import (
    Sha256RefreshTokenHasher,
)


def test_hash_and_verify_refresh_token() -> None:
    hasher = Sha256RefreshTokenHasher()
    refresh_token = "opaque-refresh-token"
    refresh_token_hash = hasher.hash(refresh_token)

    assert hasher.verify(refresh_token, refresh_token_hash) is True


def test_verify_rejects_incorrect_refresh_token() -> None:
    hasher = Sha256RefreshTokenHasher()
    refresh_token_hash = hasher.hash("opaque-refresh-token")

    assert hasher.verify("different-token", refresh_token_hash) is False
