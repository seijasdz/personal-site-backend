from functools import lru_cache
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

TEST_JWT_KEYS_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "jwt_keys"


@lru_cache
def get_test_jwt_key_paths() -> tuple[Path, Path]:
    TEST_JWT_KEYS_DIR.mkdir(parents=True, exist_ok=True)
    signing_key_path = TEST_JWT_KEYS_DIR / "signing.pem"
    verifying_key_path = TEST_JWT_KEYS_DIR / "verifying.pem"

    if signing_key_path.is_file() and verifying_key_path.is_file():
        return signing_key_path, verifying_key_path

    private_key = ed25519.Ed25519PrivateKey.generate()
    public_key = private_key.public_key()
    signing_key_path.write_bytes(
        private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
    verifying_key_path.write_bytes(
        public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )
    return signing_key_path, verifying_key_path


def get_test_jwt_key_pems() -> tuple[str, str]:
    signing_key_path, verifying_key_path = get_test_jwt_key_paths()
    return (
        signing_key_path.read_text(encoding="utf-8"),
        verifying_key_path.read_text(encoding="utf-8"),
    )
