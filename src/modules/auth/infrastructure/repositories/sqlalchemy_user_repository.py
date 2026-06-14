from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.auth.domain.entities.user import User
from modules.auth.domain.repositories.user_repository import UserRepository
from modules.auth.domain.value_objects.email import Email
from modules.auth.infrastructure.database.user_model import UserModel
from modules.auth.infrastructure.mappers.user_mapper import UserMapper


class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: UUID) -> User | None:
        model = await self._session.get(UserModel, user_id)
        if model is None:
            return None
        return UserMapper.to_domain(model)

    async def get_by_email(self, email: Email) -> User | None:
        statement = select(UserModel).where(UserModel.email == email.value)
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return UserMapper.to_domain(model)

    async def save(self, user: User) -> None:
        model = await self._session.get(UserModel, user.id)
        if model is None:
            self._session.add(UserMapper.to_model(user))
        else:
            UserMapper.update_model(model, user)
        await self._session.flush()
