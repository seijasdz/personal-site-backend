from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

EntityT = TypeVar("EntityT")
ModelT = TypeVar("ModelT")


class RepositorySessionSupport:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @property
    def session(self) -> AsyncSession:
        return self._session


async def flush_session(session: AsyncSession) -> None:
    await session.flush()


async def upsert_and_flush[EntityT, ModelT](
    session: AsyncSession,
    *,
    entity_id: UUID,
    model_cls: type[ModelT],
    entity: EntityT,
    to_model: Callable[[EntityT], ModelT],
    update_model: Callable[[ModelT, EntityT], None],
) -> None:
    model = await session.get(model_cls, entity_id)
    if model is None:
        session.add(to_model(entity))
    else:
        update_model(model, entity)
    await session.flush()
