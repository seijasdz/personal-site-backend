from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519


def validate_jwt_key_path(value: object, *, field_name: str) -> Path:
    if value is None:
        raise ValueError(f"{field_name} must not be empty")

    path = Path(str(value)).expanduser()
    if not path.is_file():
        raise ValueError(f"{field_name} must point to an existing file")

    return path


def validate_token_ttl_seconds(value: object, *, field_name: str) -> int:
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped.isdigit():
            raise ValueError(f"{field_name} must be a positive integer")
        value = int(stripped)

    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{field_name} must be a positive integer")

    if value <= 0:
        raise ValueError(f"{field_name} must be a positive integer")

    return value


def validate_ed25519_private_key(path: Path) -> None:
    key_bytes = path.read_bytes()
    try:
        key = serialization.load_pem_private_key(key_bytes, password=None)
    except ValueError as exc:
        raise ValueError(
            f"{path} must contain a valid PEM-encoded private key"
        ) from exc

    if not isinstance(key, ed25519.Ed25519PrivateKey):
        raise ValueError(f"{path} must contain an Ed25519 private key")


def validate_ed25519_public_key(path: Path) -> None:
    key_bytes = path.read_bytes()
    try:
        key = serialization.load_pem_public_key(key_bytes)
    except ValueError as exc:
        raise ValueError(f"{path} must contain a valid PEM-encoded public key") from exc

    if not isinstance(key, ed25519.Ed25519PublicKey):
        raise ValueError(f"{path} must contain an Ed25519 public key")
