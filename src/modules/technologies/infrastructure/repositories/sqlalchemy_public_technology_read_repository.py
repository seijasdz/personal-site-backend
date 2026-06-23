from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.technologies.domain.read_models.public_technology_read_models import (
    PublicTechnologyDetailReadModel,
    PublicTechnologyListItemReadModel,
)
from modules.technologies.domain.repositories.public_technology_read_repository import (  # noqa: E501
    PublicTechnologyReadRepository,
)
from modules.technologies.infrastructure.database.technology_model import (
    TechnologyModel,
)
from modules.technologies.infrastructure.repositories.public_technology_read_mapping import (  # noqa: E501
    map_detail_model,
    map_list_item_model,
)


class SqlAlchemyPublicTechnologyReadRepository(PublicTechnologyReadRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_slug(self, slug: str) -> PublicTechnologyDetailReadModel | None:
        statement = select(TechnologyModel).where(
            TechnologyModel.slug == slug,
            TechnologyModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return map_detail_model(model)

    async def list_technologies(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[PublicTechnologyListItemReadModel]:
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
        models = result.scalars().all()

        return PaginatedResult(
            items=[map_list_item_model(model) for model in models],
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )
