from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.architecture.domain.read_models.public_architecture_entry_read_models import (
    PublicArchitectureEntryDetailReadModel,
    PublicArchitectureEntryListFilters,
    PublicArchitectureEntryListItemReadModel,
)
from modules.architecture.domain.repositories.public_architecture_entry_read_repository import (  # noqa: E501
    PublicArchitectureEntryReadRepository,
)
from modules.architecture.infrastructure.database.architecture_models import (
    ArchitectureEntryModel,
    ArchitectureEntryTechnologyModel,
)
from modules.architecture.infrastructure.repositories.public_architecture_entry_read_mapping import (  # noqa: E501
    map_detail_model,
    map_list_item_model,
)
from shared.domain.enums.publication_status import PublicationStatus


class SqlAlchemyPublicArchitectureEntryReadRepository(
    PublicArchitectureEntryReadRepository
):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_published_by_slug(
        self,
        slug: str,
    ) -> PublicArchitectureEntryDetailReadModel | None:
        statement = select(ArchitectureEntryModel).where(
            ArchitectureEntryModel.slug == slug,
            ArchitectureEntryModel.publication_status == PublicationStatus.PUBLISHED,
            ArchitectureEntryModel.deleted_at.is_(None),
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
        filters: PublicArchitectureEntryListFilters,
    ) -> PaginatedResult[PublicArchitectureEntryListItemReadModel]:
        conditions = [
            ArchitectureEntryModel.publication_status == PublicationStatus.PUBLISHED,
            ArchitectureEntryModel.deleted_at.is_(None),
        ]
        if filters.featured is not None:
            conditions.append(ArchitectureEntryModel.is_featured == filters.featured)

        count_statement = (
            select(func.count())
            .select_from(ArchitectureEntryModel)
            .where(*conditions)
        )
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(ArchitectureEntryModel)
            .where(*conditions)
            .order_by(
                ArchitectureEntryModel.created_at.desc(),
                ArchitectureEntryModel.title.asc(),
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
    ) -> list[ArchitectureEntryTechnologyModel]:
        statement = (
            select(ArchitectureEntryTechnologyModel)
            .where(ArchitectureEntryTechnologyModel.architecture_entry_id == entry_id)
            .order_by(ArchitectureEntryTechnologyModel.display_order.asc())
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())
