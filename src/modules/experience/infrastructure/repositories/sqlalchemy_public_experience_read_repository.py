from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.experience.domain.read_models.public_experience_read_models import (
    PublicExperienceListItemReadModel,
)
from modules.experience.domain.repositories.public_experience_read_repository import (
    PublicExperienceReadRepository,
)
from modules.experience.infrastructure.database.experience_entry_model import (
    ExperienceEntryModel,
)
from modules.experience.infrastructure.database.experience_entry_technology_model import (  # noqa: E501
    ExperienceEntryTechnologyModel,
)
from modules.experience.infrastructure.repositories.public_experience_read_mapping import (  # noqa: E501
    map_list_item_model,
)


class SqlAlchemyPublicExperienceReadRepository(PublicExperienceReadRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_entries(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[PublicExperienceListItemReadModel]:
        count_statement = select(func.count()).select_from(ExperienceEntryModel)
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(ExperienceEntryModel)
            .order_by(
                ExperienceEntryModel.display_order.asc(),
                ExperienceEntryModel.start_date.desc(),
            )
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        models = result.scalars().all()

        items: list[PublicExperienceListItemReadModel] = []
        for model in models:
            technology_models = await self._load_technology_models(model.id)
            items.append(
                map_list_item_model(model, technology_models=technology_models)
            )

        return PaginatedResult(
            items=items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def _load_technology_models(
        self,
        experience_id,
    ) -> list[ExperienceEntryTechnologyModel]:
        statement = (
            select(ExperienceEntryTechnologyModel)
            .where(
                ExperienceEntryTechnologyModel.experience_entry_id == experience_id
            )
            .order_by(ExperienceEntryTechnologyModel.display_order.asc())
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())
