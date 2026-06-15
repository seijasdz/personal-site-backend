from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.technologies.domain.entities.technology import Technology
from modules.technologies.domain.exceptions.technology_errors import (
    DuplicateTechnologyNameError,
    DuplicateTechnologySlugError,
)
from modules.technologies.domain.repositories.technology_repository import (
    TechnologyRepository,
)
from modules.technologies.infrastructure.database.technology_model import (
    TechnologyModel,
)
from modules.technologies.infrastructure.mappers.technology_mapper import (
    TechnologyMapper,
)


class SqlAlchemyTechnologyRepository(TechnologyRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, technology_id: UUID) -> Technology | None:
        statement = select(TechnologyModel).where(
            TechnologyModel.id == technology_id,
            TechnologyModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return TechnologyMapper.to_domain(model)

    async def get_by_slug(self, slug: str) -> Technology | None:
        statement = select(TechnologyModel).where(
            TechnologyModel.slug == slug,
            TechnologyModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return TechnologyMapper.to_domain(model)

    async def list_active(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[Technology]:
        count_statement = (
            select(func.count())
            .select_from(TechnologyModel)
            .where(TechnologyModel.deleted_at.is_(None))
        )
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(TechnologyModel)
            .where(TechnologyModel.deleted_at.is_(None))
            .order_by(TechnologyModel.name.asc())
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        items = [
            TechnologyMapper.to_domain(model) for model in result.scalars().all()
        ]

        return PaginatedResult(
            items=items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def save(self, technology: Technology) -> None:
        try:
            model = await self._session.get(TechnologyModel, technology.id)
            if model is None:
                self._session.add(TechnologyMapper.to_model(technology))
            else:
                TechnologyMapper.update_model(model, technology)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "technologies_slug" in message or "slug" in message:
        return DuplicateTechnologySlugError(
            "Technology with the same slug already exists."
        )
    if "technologies_name" in message or "name" in message:
        return DuplicateTechnologyNameError(
            "Technology with the same name already exists."
        )
    return DuplicateTechnologySlugError(
        "Technology violates a uniqueness constraint."
    )
