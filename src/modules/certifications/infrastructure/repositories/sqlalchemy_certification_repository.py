from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.certifications.domain.entities.certification import Certification
from modules.certifications.domain.exceptions.certification_errors import (
    DuplicateCertificationSlugError,
    InvalidCertificationError,
)
from modules.certifications.domain.repositories.certification_repository import (
    CertificationRepository,
)
from modules.certifications.infrastructure.database.certification_model import (
    CertificationModel,
)
from modules.certifications.infrastructure.database.certification_technology_model import (  # noqa: E501
    CertificationTechnologyModel,
)
from modules.certifications.infrastructure.mappers.certification_mapper import (
    CertificationMapper,
)


class SqlAlchemyCertificationRepository(CertificationRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, certification_id: UUID) -> Certification | None:
        model = await self._session.get(CertificationModel, certification_id)
        if model is None:
            return None
        technology_models = await self._load_technology_models(certification_id)
        return CertificationMapper.to_domain(
            model,
            technology_models=technology_models,
        )

    async def get_by_slug(self, slug: str) -> Certification | None:
        statement = select(CertificationModel).where(CertificationModel.slug == slug)
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        technology_models = await self._load_technology_models(model.id)
        return CertificationMapper.to_domain(
            model,
            technology_models=technology_models,
        )

    async def list_certifications(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[Certification]:
        count_statement = select(func.count()).select_from(CertificationModel)
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(CertificationModel)
            .order_by(
                CertificationModel.issued_at.desc(),
                CertificationModel.title.asc(),
            )
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        models = result.scalars().all()

        items: list[Certification] = []
        for model in models:
            technology_models = await self._load_technology_models(model.id)
            items.append(
                CertificationMapper.to_domain(
                    model,
                    technology_models=technology_models,
                )
            )

        return PaginatedResult(
            items=items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def save(self, certification: Certification) -> None:
        try:
            model = await self._session.get(CertificationModel, certification.id)
            if model is None:
                self._session.add(CertificationMapper.to_model(certification))
            else:
                CertificationMapper.update_model(model, certification)
            await self._session.flush()

            await self._session.execute(
                delete(CertificationTechnologyModel).where(
                    CertificationTechnologyModel.certification_id == certification.id
                )
            )
            for technology_model in CertificationMapper.to_technology_models(
                certification
            ):
                self._session.add(technology_model)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error

    async def delete(self, certification_id: UUID) -> None:
        model = await self._session.get(CertificationModel, certification_id)
        if model is not None:
            await self._session.delete(model)
            await self._session.flush()

    async def _load_technology_models(
        self,
        certification_id: UUID,
    ) -> list[CertificationTechnologyModel]:
        statement = select(CertificationTechnologyModel).where(
            CertificationTechnologyModel.certification_id == certification_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "certifications_slug" in message or "slug" in message:
        return DuplicateCertificationSlugError(
            "Certification with the same slug already exists."
        )
    return InvalidCertificationError("Certification violates a database constraint.")
