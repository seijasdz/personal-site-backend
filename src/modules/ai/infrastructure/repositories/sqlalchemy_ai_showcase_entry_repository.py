from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.ai.domain.entities.ai_showcase_entry import AiShowcaseEntry
from modules.ai.domain.exceptions.ai_showcase_errors import (
    DuplicateAiShowcaseEntrySlugError,
    InvalidAiShowcaseEntryError,
)
from modules.ai.domain.repositories.ai_showcase_entry_repository import (
    AiShowcaseEntryRepository,
)
from modules.ai.infrastructure.database.ai_showcase_models import (
    AiShowcaseEntryModel,
    AiShowcaseEntryTechnologyModel,
    AiShowcaseRelatedEntryModel,
)
from modules.ai.infrastructure.mappers.ai_showcase_entry_mapper import (
    AiShowcaseEntryMapper,
)


class SqlAlchemyAiShowcaseEntryRepository(AiShowcaseEntryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, ai_showcase_entry_id: UUID) -> AiShowcaseEntry | None:
        statement = select(AiShowcaseEntryModel).where(
            AiShowcaseEntryModel.id == ai_showcase_entry_id,
            AiShowcaseEntryModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return await self._to_domain(model)

    async def get_by_slug(self, slug: str) -> AiShowcaseEntry | None:
        statement = select(AiShowcaseEntryModel).where(
            AiShowcaseEntryModel.slug == slug,
            AiShowcaseEntryModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return await self._to_domain(model)

    async def exists(self, ai_showcase_entry_id: UUID) -> bool:
        statement = select(func.count()).select_from(AiShowcaseEntryModel).where(
            AiShowcaseEntryModel.id == ai_showcase_entry_id,
            AiShowcaseEntryModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        return int(result.scalar_one()) > 0

    async def list_ai_showcase_entries(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[AiShowcaseEntry]:
        count_statement = (
            select(func.count())
            .select_from(AiShowcaseEntryModel)
            .where(AiShowcaseEntryModel.deleted_at.is_(None))
        )
        total = int((await self._session.execute(count_statement)).scalar_one())

        statement = (
            select(AiShowcaseEntryModel)
            .where(AiShowcaseEntryModel.deleted_at.is_(None))
            .order_by(
                AiShowcaseEntryModel.created_at.desc(),
                AiShowcaseEntryModel.title.asc(),
            )
            .offset(page_request.offset)
            .limit(page_request.limit)
        )
        result = await self._session.execute(statement)
        models = result.scalars().all()

        items: list[AiShowcaseEntry] = []
        for model in models:
            items.append(await self._to_domain(model))

        return PaginatedResult(
            items=items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def save(self, ai_showcase_entry: AiShowcaseEntry) -> None:
        try:
            model = await self._session.get(
                AiShowcaseEntryModel,
                ai_showcase_entry.id,
            )
            if model is None:
                self._session.add(AiShowcaseEntryMapper.to_model(ai_showcase_entry))
            else:
                AiShowcaseEntryMapper.update_model(model, ai_showcase_entry)
            await self._session.flush()

            await self._session.execute(
                delete(AiShowcaseEntryTechnologyModel).where(
                    AiShowcaseEntryTechnologyModel.ai_showcase_entry_id
                    == ai_showcase_entry.id
                )
            )
            await self._session.execute(
                delete(AiShowcaseRelatedEntryModel).where(
                    AiShowcaseRelatedEntryModel.ai_showcase_entry_id
                    == ai_showcase_entry.id
                )
            )
            for technology_model in AiShowcaseEntryMapper.to_technology_models(
                ai_showcase_entry
            ):
                self._session.add(technology_model)
            for related_model in AiShowcaseEntryMapper.to_related_entry_models(
                ai_showcase_entry
            ):
                self._session.add(related_model)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error

    async def _to_domain(self, model: AiShowcaseEntryModel) -> AiShowcaseEntry:
        technology_models = await self._load_technology_models(model.id)
        related_entry_models = await self._load_related_entry_models(model.id)
        return AiShowcaseEntryMapper.to_domain(
            model,
            technology_models=technology_models,
            related_entry_models=related_entry_models,
        )

    async def _load_technology_models(
        self,
        ai_showcase_entry_id: UUID,
    ) -> list[AiShowcaseEntryTechnologyModel]:
        statement = select(AiShowcaseEntryTechnologyModel).where(
            AiShowcaseEntryTechnologyModel.ai_showcase_entry_id
            == ai_showcase_entry_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def _load_related_entry_models(
        self,
        ai_showcase_entry_id: UUID,
    ) -> list[AiShowcaseRelatedEntryModel]:
        statement = select(AiShowcaseRelatedEntryModel).where(
            AiShowcaseRelatedEntryModel.ai_showcase_entry_id
            == ai_showcase_entry_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "ai_showcase_entries_slug" in message or "slug" in message:
        return DuplicateAiShowcaseEntrySlugError(
            "AI showcase entry with the same slug already exists."
        )
    return InvalidAiShowcaseEntryError(
        "AI showcase entry violates a database constraint."
    )
