from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.services.domain.entities.service import Service
from modules.services.domain.exceptions.service_errors import DuplicateServiceSlugError
from modules.services.domain.repositories.service_repository import ServiceRepository
from modules.services.infrastructure.database.service_model import ServiceModel
from modules.services.infrastructure.mappers.service_mapper import ServiceMapper


class SqlAlchemyServiceRepository(ServiceRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, service_id: UUID) -> Service | None:
        model = await self._session.get(ServiceModel, service_id)
        if model is None:
            return None
        return ServiceMapper.to_domain(model)

    async def get_by_slug(self, slug: str) -> Service | None:
        statement = select(ServiceModel).where(ServiceModel.slug == slug)
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return ServiceMapper.to_domain(model)

    async def list_services(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[Service]:
        count_statement = select(func.count()).select_from(ServiceModel)
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(ServiceModel)
            .order_by(ServiceModel.display_order.asc(), ServiceModel.title.asc())
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        items = [ServiceMapper.to_domain(model) for model in result.scalars().all()]

        return PaginatedResult(
            items=items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def save(self, service: Service) -> None:
        try:
            model = await self._session.get(ServiceModel, service.id)
            if model is None:
                self._session.add(ServiceMapper.to_model(service))
            else:
                ServiceMapper.update_model(model, service)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error

    async def delete(self, service_id: UUID) -> None:
        model = await self._session.get(ServiceModel, service_id)
        if model is not None:
            await self._session.delete(model)
            await self._session.flush()


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "services_slug" in message or "slug" in message:
        return DuplicateServiceSlugError("Service with the same slug already exists.")
    return DuplicateServiceSlugError("Service violates a uniqueness constraint.")
