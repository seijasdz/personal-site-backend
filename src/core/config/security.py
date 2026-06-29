from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519
from pydantic import SecretStr


def validate_jwt_key_path(value: object, *, field_name: str) -> Path:
    if value is None:
        raise ValueError(f"{field_name} must not be empty")

    path = Path(str(value)).expanduser()
    if not path.is_file():
        raise ValueError(f"{field_name} must point to an existing file")

    return path


def normalize_optional_jwt_key_path(
    value: object,
    *,
    field_name: str,
) -> Path | None:
    if value is None:
        return None

    if isinstance(value, str) and not value.strip():
        return None

    return validate_jwt_key_path(value, field_name=field_name)


def normalize_optional_jwt_key_pem(
    value: object,
    *,
    field_name: str,
) -> SecretStr | None:
    if value is None:
        return None

    if isinstance(value, SecretStr):
        pem = value.get_secret_value().strip()
    else:
        pem = str(value).strip()

    if not pem:
        return None

    return SecretStr(pem)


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


def _load_ed25519_private_key(
    key_bytes: bytes, *, source: str
) -> ed25519.Ed25519PrivateKey:
    try:
        key = serialization.load_pem_private_key(key_bytes, password=None)
    except ValueError as exc:
        raise ValueError(
            f"{source} must contain a valid PEM-encoded private key"
        ) from exc

    if not isinstance(key, ed25519.Ed25519PrivateKey):
        raise ValueError(f"{source} must contain an Ed25519 private key")

    return key


def _load_ed25519_public_key(
    key_bytes: bytes, *, source: str
) -> ed25519.Ed25519PublicKey:
    try:
        key = serialization.load_pem_public_key(key_bytes)
    except ValueError as exc:
        raise ValueError(
            f"{source} must contain a valid PEM-encoded public key"
        ) from exc

    if not isinstance(key, ed25519.Ed25519PublicKey):
        raise ValueError(f"{source} must contain an Ed25519 public key")

    return key


def validate_ed25519_private_key(path: Path) -> None:
    _load_ed25519_private_key(path.read_bytes(), source=str(path))


def validate_ed25519_public_key(path: Path) -> None:
    _load_ed25519_public_key(path.read_bytes(), source=str(path))


def validate_ed25519_private_key_pem(pem: str) -> None:
    _load_ed25519_private_key(pem.strip().encode(), source="JWT_SIGNING_KEY")


def validate_ed25519_public_key_pem(pem: str) -> None:
    _load_ed25519_public_key(pem.strip().encode(), source="JWT_VERIFYING_KEY")
