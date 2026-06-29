from pathlib import Path

import pytest
from tests.helpers.security import get_test_jwt_key_pems
from tests.helpers.settings import make_test_settings

from core.security.ed25519_keys import Ed25519KeyLoader


def test_ed25519_key_loader_loads_valid_key_pair_from_pem() -> None:
    signing_pem, verifying_pem = get_test_jwt_key_pems()
    key_material = Ed25519KeyLoader.load_from_pem(
        signing_key_pem=signing_pem,
        verifying_key_pem=verifying_pem,
    )

    assert key_material.signing_key_pem.startswith(b"-----BEGIN PRIVATE KEY-----")
    assert key_material.verifying_key_pem.startswith(b"-----BEGIN PUBLIC KEY-----")


def test_ed25519_key_loader_loads_valid_key_pair() -> None:
    settings = make_test_settings()
    key_material = Ed25519KeyLoader.load(
        signing_key_path=settings.jwt_signing_key_path,
        verifying_key_path=settings.jwt_verifying_key_path,
    )

    assert key_material.signing_key_pem.startswith(b"-----BEGIN PRIVATE KEY-----")
    assert key_material.verifying_key_pem.startswith(b"-----BEGIN PUBLIC KEY-----")


def test_ed25519_key_loader_rejects_invalid_private_key(tmp_path: Path) -> None:
    settings = make_test_settings()
    invalid_private = tmp_path / "invalid-private.pem"
    invalid_private.write_text("not-a-key", encoding="utf-8")

    with pytest.raises(ValueError, match="valid PEM-encoded private key"):
        Ed25519KeyLoader.load(
            signing_key_path=invalid_private,
            verifying_key_path=settings.jwt_verifying_key_path,
        )


def test_ed25519_key_loader_rejects_mismatched_public_key(tmp_path: Path) -> None:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519

    settings = make_test_settings()
    other_private = ed25519.Ed25519PrivateKey.generate()
    mismatched_public = tmp_path / "mismatched-public.pem"
    mismatched_public.write_bytes(
        other_private.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )

    with pytest.raises(ValueError, match="valid pair"):
        Ed25519KeyLoader.load(
            signing_key_path=settings.jwt_signing_key_path,
            verifying_key_path=mismatched_public,
        )
