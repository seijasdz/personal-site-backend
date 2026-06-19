from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.certifications.domain.read_models.public_certification_read_models import (
    PublicCertificationListFilters,
    PublicCertificationListItemReadModel,
)
from modules.certifications.domain.repositories.public_certification_read_repository import (  # noqa: E501
    PublicCertificationReadRepository,
)
from modules.certifications.infrastructure.database.certification_model import (
    CertificationModel,
)
from modules.certifications.infrastructure.database.certification_technology_model import (  # noqa: E501
    CertificationTechnologyModel,
)
from modules.certifications.infrastructure.repositories.public_certification_read_mapping import (  # noqa: E501
    map_list_item_model,
)


class SqlAlchemyPublicCertificationReadRepository(PublicCertificationReadRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_certifications(
        self,
        page_request: PageRequest,
        filters: PublicCertificationListFilters,
    ) -> PaginatedResult[PublicCertificationListItemReadModel]:
        conditions = []
        if filters.featured is not None:
            conditions.append(CertificationModel.is_featured == filters.featured)

        count_statement = select(func.count()).select_from(CertificationModel)
        if conditions:
            count_statement = count_statement.where(*conditions)
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = select(CertificationModel)
        if conditions:
            statement = statement.where(*conditions)
        statement = (
            statement.order_by(
                CertificationModel.issued_at.desc(),
                CertificationModel.title.asc(),
            )
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        models = result.scalars().all()

        items: list[PublicCertificationListItemReadModel] = []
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
        certification_id,
    ) -> list[CertificationTechnologyModel]:
        statement = (
            select(CertificationTechnologyModel)
            .where(CertificationTechnologyModel.certification_id == certification_id)
            .order_by(CertificationTechnologyModel.display_order.asc())
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())
