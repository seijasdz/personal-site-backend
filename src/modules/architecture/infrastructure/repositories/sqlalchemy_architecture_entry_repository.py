from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.architecture.domain.entities.architecture_entry import ArchitectureEntry
from modules.architecture.domain.exceptions.architecture_errors import (
    DuplicateArchitectureEntrySlugError,
    InvalidArchitectureEntryError,
)
from modules.architecture.domain.repositories.architecture_entry_repository import (
    ArchitectureEntryRepository,
)
from modules.architecture.infrastructure.database.architecture_models import (
    ArchitectureEntryModel,
    ArchitectureEntryTechnologyModel,
    ArchitectureRelatedEntryModel,
)
from modules.architecture.infrastructure.mappers.architecture_entry_mapper import (
    ArchitectureEntryMapper,
)


class SqlAlchemyArchitectureEntryRepository(ArchitectureEntryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, architecture_entry_id: UUID) -> ArchitectureEntry | None:
        statement = select(ArchitectureEntryModel).where(
            ArchitectureEntryModel.id == architecture_entry_id,
            ArchitectureEntryModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return await self._to_domain(model)

    async def get_by_slug(self, slug: str) -> ArchitectureEntry | None:
        statement = select(ArchitectureEntryModel).where(
            ArchitectureEntryModel.slug == slug,
            ArchitectureEntryModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return await self._to_domain(model)

    async def exists(self, architecture_entry_id: UUID) -> bool:
        statement = select(func.count()).select_from(ArchitectureEntryModel).where(
            ArchitectureEntryModel.id == architecture_entry_id,
            ArchitectureEntryModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        return int(result.scalar_one()) > 0

    async def list_architecture_entries(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[ArchitectureEntry]:
        count_statement = (
            select(func.count())
            .select_from(ArchitectureEntryModel)
            .where(ArchitectureEntryModel.deleted_at.is_(None))
        )
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(ArchitectureEntryModel)
            .where(ArchitectureEntryModel.deleted_at.is_(None))
            .order_by(
                ArchitectureEntryModel.created_at.desc(),
                ArchitectureEntryModel.title.asc(),
            )
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        models = result.scalars().all()

        items: list[ArchitectureEntry] = []
        for model in models:
            items.append(await self._to_domain(model))

        return PaginatedResult(
            items=items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def save(self, architecture_entry: ArchitectureEntry) -> None:
        try:
            model = await self._session.get(
                ArchitectureEntryModel,
                architecture_entry.id,
            )
            if model is None:
                self._session.add(ArchitectureEntryMapper.to_model(architecture_entry))
            else:
                ArchitectureEntryMapper.update_model(model, architecture_entry)
            await self._session.flush()

            await self._session.execute(
                delete(ArchitectureEntryTechnologyModel).where(
                    ArchitectureEntryTechnologyModel.architecture_entry_id
                    == architecture_entry.id
                )
            )
            await self._session.execute(
                delete(ArchitectureRelatedEntryModel).where(
                    ArchitectureRelatedEntryModel.architecture_entry_id
                    == architecture_entry.id
                )
            )
            for technology_model in ArchitectureEntryMapper.to_technology_models(
                architecture_entry
            ):
                self._session.add(technology_model)
            for related_model in ArchitectureEntryMapper.to_related_entry_models(
                architecture_entry
            ):
                self._session.add(related_model)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error

    async def _to_domain(self, model: ArchitectureEntryModel) -> ArchitectureEntry:
        technology_models = await self._load_technology_models(model.id)
        related_entry_models = await self._load_related_entry_models(model.id)
        return ArchitectureEntryMapper.to_domain(
            model,
            technology_models=technology_models,
            related_entry_models=related_entry_models,
        )

    async def _load_technology_models(
        self,
        architecture_entry_id: UUID,
    ) -> list[ArchitectureEntryTechnologyModel]:
        statement = select(ArchitectureEntryTechnologyModel).where(
            ArchitectureEntryTechnologyModel.architecture_entry_id
            == architecture_entry_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def _load_related_entry_models(
        self,
        architecture_entry_id: UUID,
    ) -> list[ArchitectureRelatedEntryModel]:
        statement = select(ArchitectureRelatedEntryModel).where(
            ArchitectureRelatedEntryModel.architecture_entry_id
            == architecture_entry_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "architecture_entries_slug" in message or "slug" in message:
        return DuplicateArchitectureEntrySlugError(
            "Architecture entry with the same slug already exists."
        )
    return InvalidArchitectureEntryError(
        "Architecture entry violates a database constraint."
    )
