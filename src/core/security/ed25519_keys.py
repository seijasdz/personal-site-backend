from dataclasses import dataclass
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

from core.config.security import (
    validate_ed25519_private_key,
    validate_ed25519_public_key,
)


@dataclass(frozen=True)
class Ed25519KeyMaterial:
    private_key: ed25519.Ed25519PrivateKey
    public_key: ed25519.Ed25519PublicKey

    @property
    def signing_key_pem(self) -> bytes:
        return self.private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )

    @property
    def verifying_key_pem(self) -> bytes:
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )


class Ed25519KeyLoader:
    @staticmethod
    def load(*, signing_key_path: Path, verifying_key_path: Path) -> Ed25519KeyMaterial:
        validate_ed25519_private_key(signing_key_path)
        validate_ed25519_public_key(verifying_key_path)

        private_key = serialization.load_pem_private_key(
            signing_key_path.read_bytes(),
            password=None,
        )
        public_key = serialization.load_pem_public_key(
            verifying_key_path.read_bytes(),
        )

        if not isinstance(private_key, ed25519.Ed25519PrivateKey):
            raise ValueError(f"{signing_key_path} must contain an Ed25519 private key")
        if not isinstance(public_key, ed25519.Ed25519PublicKey):
            raise ValueError(f"{verifying_key_path} must contain an Ed25519 public key")

        derived_public_key = private_key.public_key()
        if derived_public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        ) != public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        ):
            raise ValueError("JWT signing and verifying keys do not form a valid pair")

        return Ed25519KeyMaterial(private_key=private_key, public_key=public_key)
