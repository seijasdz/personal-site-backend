from unittest.mock import AsyncMock, Mock

import pytest

from infra.database.repository_support import flush_session, upsert_and_flush


class _DummyModel:
    pass


@pytest.mark.asyncio
async def test_flush_session_delegates_to_sqlalchemy_session() -> None:
    session = AsyncMock()

    await flush_session(session)

    session.flush.assert_awaited_once()


@pytest.mark.asyncio
async def test_upsert_and_flush_inserts_when_model_is_missing() -> None:
    session = Mock()
    session.get = AsyncMock(return_value=None)
    session.add = Mock()
    session.flush = AsyncMock()
    entity = object()
    model = _DummyModel()

    await upsert_and_flush(
        session,
        entity_id=Mock(),
        model_cls=_DummyModel,
        entity=entity,
        to_model=lambda value: model,
        update_model=lambda current_model, value: None,
    )

    session.add.assert_called_once_with(model)
    session.flush.assert_awaited_once()


@pytest.mark.asyncio
async def test_upsert_and_flush_updates_when_model_exists() -> None:
    session = Mock()
    existing_model = _DummyModel()
    session.get = AsyncMock(return_value=existing_model)
    session.add = Mock()
    session.flush = AsyncMock()
    entity = object()
    updated: list[tuple[object, object]] = []

    await upsert_and_flush(
        session,
        entity_id=Mock(),
        model_cls=_DummyModel,
        entity=entity,
        to_model=lambda value: _DummyModel(),
        update_model=lambda current_model, value: updated.append(
            (current_model, value)
        ),
    )

    session.add.assert_not_called()
    assert updated == [(existing_model, entity)]
    session.flush.assert_awaited_once()
