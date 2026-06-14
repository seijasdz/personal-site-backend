from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from tests.unit.auth.conftest import SessionFactory, UserFactory

from modules.auth.infrastructure.repositories.sqlalchemy_session_repository import (
    SqlAlchemySessionRepository,
)
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)


@pytest.mark.asyncio
async def test_save_and_get_session_by_id(db_session) -> None:
    user = UserFactory.create(
        id=uuid4(),
        email="session-owner@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    user_repository = SqlAlchemyUserRepository(db_session)
    await user_repository.save(user)

    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    expires_at = created_at + timedelta(days=30)
    session = SessionFactory.create(
        id=uuid4(),
        user_id=user.id,
        refresh_token_hash="stored-refresh-hash",
        created_at=created_at,
        expires_at=expires_at,
    )
    session_repository = SqlAlchemySessionRepository(db_session)

    await session_repository.save(session)
    loaded = await session_repository.get_by_id(session.id)

    assert loaded is not None
    assert loaded.id == session.id
    assert loaded.user_id == user.id
    assert loaded.refresh_token_hash.value == "stored-refresh-hash"
    assert loaded.expires_at == expires_at
    assert loaded.revoked_at is None
    assert loaded.last_seen_at is None


@pytest.mark.asyncio
async def test_save_updates_existing_session(db_session) -> None:
    user = UserFactory.create(
        id=uuid4(),
        email="session-update@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    user_repository = SqlAlchemyUserRepository(db_session)
    await user_repository.save(user)

    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    session = SessionFactory.create(
        id=uuid4(),
        user_id=user.id,
        created_at=created_at,
        expires_at=created_at + timedelta(days=30),
    )
    session_repository = SqlAlchemySessionRepository(db_session)
    await session_repository.save(session)

    revoked_at = created_at + timedelta(hours=2)
    last_seen_at = created_at + timedelta(hours=1)
    session.record_last_seen(at=last_seen_at)
    session.revoke(at=revoked_at)
    await session_repository.save(session)

    loaded = await session_repository.get_by_id(session.id)

    assert loaded is not None
    assert loaded.is_revoked() is True
    assert loaded.revoked_at == revoked_at
    assert loaded.last_seen_at == last_seen_at


@pytest.mark.asyncio
async def test_delete_session(db_session) -> None:
    user = UserFactory.create(
        id=uuid4(),
        email="session-delete@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    user_repository = SqlAlchemyUserRepository(db_session)
    await user_repository.save(user)

    session = SessionFactory.create(
        id=uuid4(),
        user_id=user.id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    session_repository = SqlAlchemySessionRepository(db_session)
    await session_repository.save(session)

    await session_repository.delete(session.id)
    loaded = await session_repository.get_by_id(session.id)

    assert loaded is None


@pytest.mark.asyncio
async def test_get_session_by_id_returns_none_when_missing(db_session) -> None:
    session_repository = SqlAlchemySessionRepository(db_session)

    loaded = await session_repository.get_by_id(uuid4())

    assert loaded is None


@pytest.mark.asyncio
async def test_get_session_by_refresh_token_hash(db_session) -> None:
    user = UserFactory.create(
        id=uuid4(),
        email="session-hash@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    user_repository = SqlAlchemyUserRepository(db_session)
    await user_repository.save(user)

    session = SessionFactory.create(
        id=uuid4(),
        user_id=user.id,
        refresh_token_hash="lookup-refresh-hash",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    session_repository = SqlAlchemySessionRepository(db_session)
    await session_repository.save(session)

    from modules.auth.domain.value_objects.refresh_token_hash import RefreshTokenHash

    loaded = await session_repository.get_by_refresh_token_hash(
        RefreshTokenHash("lookup-refresh-hash")
    )

    assert loaded is not None
    assert loaded.id == session.id
