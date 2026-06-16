from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.ai.domain.read_models.public_ai_showcase_entry_read_models import (
    PublicAiShowcaseEntryDetailReadModel,
    PublicAiShowcaseEntryListFilters,
    PublicAiShowcaseEntryListItemReadModel,
)
from modules.ai.domain.repositories.public_ai_showcase_entry_read_repository import (
    PublicAiShowcaseEntryReadRepository,
)
from modules.ai.infrastructure.database.ai_showcase_models import (
    AiShowcaseEntryModel,
    AiShowcaseEntryTechnologyModel,
)
from modules.ai.infrastructure.repositories.public_ai_showcase_entry_read_mapping import (  # noqa: E501
    map_detail_model,
    map_list_item_model,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyPublicAiShowcaseEntryReadRepository(
    PublicAiShowcaseEntryReadRepository
):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_published_by_slug(
        self,
        slug: str,
    ) -> PublicAiShowcaseEntryDetailReadModel | None:
        statement = select(AiShowcaseEntryModel).where(
            AiShowcaseEntryModel.slug == slug,
            AiShowcaseEntryModel.publication_status == PublicationStatus.PUBLISHED,
            AiShowcaseEntryModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        technology_models = await self._load_technology_models(model.id)
        return map_detail_model(model, technology_models=technology_models)

    async def list_published(
        self,
        page_request: PageRequest,
        filters: PublicAiShowcaseEntryListFilters,
    ) -> PaginatedResult[PublicAiShowcaseEntryListItemReadModel]:
        conditions = [
            AiShowcaseEntryModel.publication_status == PublicationStatus.PUBLISHED,
            AiShowcaseEntryModel.deleted_at.is_(None),
        ]
        if filters.featured is not None:
            conditions.append(AiShowcaseEntryModel.is_featured == filters.featured)

        count_statement = (
            select(func.count())
            .select_from(AiShowcaseEntryModel)
            .where(*conditions)
        )
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(AiShowcaseEntryModel)
            .where(*conditions)
            .order_by(
                AiShowcaseEntryModel.created_at.desc(),
                AiShowcaseEntryModel.title.asc(),
            )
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

    async def _load_technology_models(
        self,
        entry_id,
    ) -> list[AiShowcaseEntryTechnologyModel]:
        statement = (
            select(AiShowcaseEntryTechnologyModel)
            .where(AiShowcaseEntryTechnologyModel.ai_showcase_entry_id == entry_id)
            .order_by(AiShowcaseEntryTechnologyModel.display_order.asc())
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())
