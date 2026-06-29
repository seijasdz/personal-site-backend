from dataclasses import dataclass
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

from core.config.security import (
    _load_ed25519_private_key,
    _load_ed25519_public_key,
    validate_ed25519_private_key,
    validate_ed25519_private_key_pem,
    validate_ed25519_public_key,
    validate_ed25519_public_key_pem,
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


def _build_key_material(
    private_key: ed25519.Ed25519PrivateKey,
    public_key: ed25519.Ed25519PublicKey,
    *,
    signing_source: str,
    verifying_source: str,
) -> Ed25519KeyMaterial:
    derived_public_key = private_key.public_key()
    if derived_public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    ) != public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    ):
        raise ValueError(
            f"{signing_source} and {verifying_source} do not form a valid pair"
        )

    return Ed25519KeyMaterial(private_key=private_key, public_key=public_key)


class Ed25519KeyLoader:
    @staticmethod
    def load_from_pem(
        *,
        signing_key_pem: str,
        verifying_key_pem: str,
    ) -> Ed25519KeyMaterial:
        validate_ed25519_private_key_pem(signing_key_pem)
        validate_ed25519_public_key_pem(verifying_key_pem)

        private_key = _load_ed25519_private_key(
            signing_key_pem.strip().encode(),
            source="JWT_SIGNING_KEY",
        )
        public_key = _load_ed25519_public_key(
            verifying_key_pem.strip().encode(),
            source="JWT_VERIFYING_KEY",
        )

        return _build_key_material(
            private_key,
            public_key,
            signing_source="JWT_SIGNING_KEY",
            verifying_source="JWT_VERIFYING_KEY",
        )

    @staticmethod
    def load(*, signing_key_path: Path, verifying_key_path: Path) -> Ed25519KeyMaterial:
        validate_ed25519_private_key(signing_key_path)
        validate_ed25519_public_key(verifying_key_path)

        private_key = _load_ed25519_private_key(
            signing_key_path.read_bytes(),
            source=str(signing_key_path),
        )
        public_key = _load_ed25519_public_key(
            verifying_key_path.read_bytes(),
            source=str(verifying_key_path),
        )

        return _build_key_material(
            private_key,
            public_key,
            signing_source=str(signing_key_path),
            verifying_source=str(verifying_key_path),
        )

    @staticmethod
    def load_from_settings(settings: object) -> Ed25519KeyMaterial:
        signing_key = getattr(settings, "jwt_signing_key", None)
        verifying_key = getattr(settings, "jwt_verifying_key", None)
        signing_key_path = getattr(settings, "jwt_signing_key_path", None)
        verifying_key_path = getattr(settings, "jwt_verifying_key_path", None)

        if signing_key is not None and verifying_key is not None:
            return Ed25519KeyLoader.load_from_pem(
                signing_key_pem=signing_key.get_secret_value(),
                verifying_key_pem=verifying_key.get_secret_value(),
            )

        if signing_key_path is not None and verifying_key_path is not None:
            return Ed25519KeyLoader.load(
                signing_key_path=signing_key_path,
                verifying_key_path=verifying_key_path,
            )

        raise ValueError(
            "JWT keys must be configured via JWT_SIGNING_KEY and JWT_VERIFYING_KEY "
            "or JWT_SIGNING_KEY_PATH and JWT_VERIFYING_KEY_PATH."
        )
