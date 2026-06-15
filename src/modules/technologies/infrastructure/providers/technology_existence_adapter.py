from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)
from modules.technologies.infrastructure.repositories.sqlalchemy_technology_repository import (  # noqa: E501
    SqlAlchemyTechnologyRepository,
)


class TechnologyExistenceAdapter(TechnologyExistencePort):
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
    ) -> None:
        self._session_factory = session_factory

    async def exists(self, technology_id: UUID) -> bool:
        async with self._session_factory() as session:
            repository = SqlAlchemyTechnologyRepository(session)
            technology = await repository.get_by_id(technology_id)
            return technology is not None
