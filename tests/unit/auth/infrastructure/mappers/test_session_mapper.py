from datetime import UTC, datetime, timedelta
from uuid import uuid4

from tests.unit.auth.conftest import SessionFactory

from modules.auth.infrastructure.database.session_model import SessionModel
from modules.auth.infrastructure.mappers.session_mapper import SessionMapper


def test_session_mapper_to_domain_maps_all_fields() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    expires_at = created_at + timedelta(days=7)
    session = SessionFactory.create(
        user_id=uuid4(),
        refresh_token_hash="mapper-refresh-hash",
        created_at=created_at,
        expires_at=expires_at,
    )
    model = SessionMapper.to_model(session)

    domain = SessionMapper.to_domain(model)

    assert domain.id == session.id
    assert domain.user_id == session.user_id
    assert domain.refresh_token_hash.value == "mapper-refresh-hash"
    assert domain.expires_at == expires_at
    assert domain.revoked_at is None
    assert domain.last_seen_at is None
    assert domain.created_at == created_at


def test_session_mapper_update_model_applies_entity_state() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    session = SessionFactory.create(
        created_at=created_at,
        expires_at=created_at + timedelta(days=7),
    )
    model = SessionModel(
        id=session.id,
        user_id=uuid4(),
        refresh_token_hash="old-hash",
        expires_at=created_at + timedelta(days=1),
        revoked_at=None,
        last_seen_at=None,
        created_at=created_at,
    )
    last_seen_at = created_at + timedelta(hours=1)
    revoked_at = created_at + timedelta(hours=3)
    session.record_last_seen(at=last_seen_at)
    session.revoke(at=revoked_at)

    SessionMapper.update_model(model, session)

    assert model.user_id == session.user_id
    assert model.refresh_token_hash == session.refresh_token_hash.value
    assert model.expires_at == session.expires_at
    assert model.revoked_at == revoked_at
    assert model.last_seen_at == last_seen_at
