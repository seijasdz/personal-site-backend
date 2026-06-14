from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.auth.domain.entities.session import Session
from modules.auth.domain.repositories.session_repository import SessionRepository
from modules.auth.domain.value_objects.refresh_token_hash import RefreshTokenHash
from modules.auth.infrastructure.database.session_model import SessionModel
from modules.auth.infrastructure.mappers.session_mapper import SessionMapper


class SqlAlchemySessionRepository(SessionRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, session_id: UUID) -> Session | None:
        model = await self._session.get(SessionModel, session_id)
        if model is None:
            return None
        return SessionMapper.to_domain(model)

    async def get_by_refresh_token_hash(
        self,
        refresh_token_hash: RefreshTokenHash,
    ) -> Session | None:
        statement = select(SessionModel).where(
            SessionModel.refresh_token_hash == refresh_token_hash.value
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return SessionMapper.to_domain(model)

    async def save(self, session: Session) -> None:
        model = await self._session.get(SessionModel, session.id)
        if model is None:
            self._session.add(SessionMapper.to_model(session))
        else:
            SessionMapper.update_model(model, session)
        await self._session.flush()

    async def delete(self, session_id: UUID) -> None:
        model = await self._session.get(SessionModel, session_id)
        if model is not None:
            await self._session.delete(model)
            await self._session.flush()
