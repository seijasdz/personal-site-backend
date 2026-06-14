from datetime import UTC, datetime, timedelta

import pytest
from tests.unit.auth.conftest import SessionFactory

from modules.auth.domain.exceptions.identity_errors import (
    SessionAlreadyRevokedError,
    SessionExpiredError,
)


def test_create_session_starts_unrevoked_and_without_last_seen() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    expires_at = created_at + timedelta(days=30)

    session = SessionFactory.create(created_at=created_at, expires_at=expires_at)

    assert session.revoked_at is None
    assert session.last_seen_at is None
    assert session.created_at == created_at
    assert session.expires_at == expires_at


def test_revoke_marks_session_as_revoked() -> None:
    session = SessionFactory.create()
    revoked_at = session.created_at + timedelta(hours=1)

    session.revoke(at=revoked_at)

    assert session.is_revoked() is True
    assert session.revoked_at == revoked_at


def test_revoke_rejects_already_revoked_session() -> None:
    session = SessionFactory.build(revoked_at=datetime(2026, 1, 2, tzinfo=UTC))

    with pytest.raises(SessionAlreadyRevokedError, match="already revoked"):
        session.revoke(at=datetime(2026, 1, 3, tzinfo=UTC))


def test_is_expired_detects_expired_session() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    expires_at = created_at + timedelta(hours=1)
    session = SessionFactory.create(created_at=created_at, expires_at=expires_at)

    assert session.is_expired(at=expires_at) is True
    assert session.is_expired(at=expires_at - timedelta(seconds=1)) is False


def test_is_usable_requires_active_unexpired_session() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    expires_at = created_at + timedelta(hours=1)
    session = SessionFactory.create(created_at=created_at, expires_at=expires_at)

    assert session.is_usable(at=created_at) is True

    session.revoke(at=created_at + timedelta(minutes=30))
    assert session.is_usable(at=created_at + timedelta(minutes=31)) is False

    active_session = SessionFactory.create(
        created_at=created_at,
        expires_at=expires_at,
    )
    assert active_session.is_usable(at=expires_at) is False


def test_record_last_seen_updates_timestamp_for_active_session() -> None:
    session = SessionFactory.create()
    last_seen_at = session.created_at + timedelta(minutes=5)

    session.record_last_seen(at=last_seen_at)

    assert session.last_seen_at == last_seen_at


def test_record_last_seen_rejects_revoked_session() -> None:
    session = SessionFactory.build(revoked_at=datetime(2026, 1, 2, tzinfo=UTC))

    with pytest.raises(SessionAlreadyRevokedError, match="revoked session"):
        session.record_last_seen(at=datetime(2026, 1, 3, tzinfo=UTC))


def test_rotate_refresh_token_updates_hash_and_last_seen() -> None:
    session = SessionFactory.create()
    rotated_at = session.created_at + timedelta(minutes=10)
    new_hash = session.refresh_token_hash.__class__("rotated-hash")

    session.rotate_refresh_token(refresh_token_hash=new_hash, at=rotated_at)

    assert session.refresh_token_hash == new_hash
    assert session.last_seen_at == rotated_at


def test_rotate_refresh_token_rejects_revoked_session() -> None:
    session = SessionFactory.build(revoked_at=datetime(2026, 1, 2, tzinfo=UTC))

    with pytest.raises(SessionAlreadyRevokedError, match="revoked session"):
        session.rotate_refresh_token(
            refresh_token_hash=session.refresh_token_hash.__class__("new-hash"),
            at=datetime(2026, 1, 3, tzinfo=UTC),
        )


def test_rotate_refresh_token_rejects_expired_session() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    expires_at = created_at + timedelta(hours=1)
    session = SessionFactory.create(created_at=created_at, expires_at=expires_at)

    with pytest.raises(SessionExpiredError, match="expired session"):
        session.rotate_refresh_token(
            refresh_token_hash=session.refresh_token_hash.__class__("new-hash"),
            at=expires_at,
        )
