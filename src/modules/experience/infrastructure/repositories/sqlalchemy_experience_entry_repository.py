from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from modules.experience.domain.entities.experience_entry import ExperienceEntry
from modules.experience.domain.exceptions.experience_errors import (
    InvalidExperienceError,
)
from modules.experience.domain.repositories.experience_entry_repository import (
    ExperienceEntryRepository,
)
from modules.experience.infrastructure.database.experience_entry_model import (
    ExperienceEntryModel,
)
from modules.experience.infrastructure.database.experience_entry_technology_model import (  # noqa: E501
    ExperienceEntryTechnologyModel,
)
from modules.experience.infrastructure.mappers.experience_entry_mapper import (
    ExperienceEntryMapper,
)


class SqlAlchemyExperienceEntryRepository(ExperienceEntryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, experience_id: UUID) -> ExperienceEntry | None:
        model = await self._session.get(ExperienceEntryModel, experience_id)
        if model is None:
            return None
        technology_models = await self._load_technology_models(experience_id)
        return ExperienceEntryMapper.to_domain(
            model,
            technology_models=technology_models,
        )

    async def list_entries(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[ExperienceEntry]:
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

        items: list[ExperienceEntry] = []
        for model in models:
            technology_models = await self._load_technology_models(model.id)
            items.append(
                ExperienceEntryMapper.to_domain(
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

    async def save(self, experience_entry: ExperienceEntry) -> None:
        try:
            model = await self._session.get(ExperienceEntryModel, experience_entry.id)
            if model is None:
                self._session.add(ExperienceEntryMapper.to_model(experience_entry))
            else:
                ExperienceEntryMapper.update_model(model, experience_entry)
            await self._session.flush()

            await self._session.execute(
                delete(ExperienceEntryTechnologyModel).where(
                    ExperienceEntryTechnologyModel.experience_entry_id
                    == experience_entry.id
                )
            )
            for technology_model in ExperienceEntryMapper.to_technology_models(
                experience_entry
            ):
                self._session.add(technology_model)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error

    async def delete(self, experience_id: UUID) -> None:
        model = await self._session.get(ExperienceEntryModel, experience_id)
        if model is not None:
            await self._session.delete(model)
            await self._session.flush()

    async def _load_technology_models(
        self,
        experience_id: UUID,
    ) -> list[ExperienceEntryTechnologyModel]:
        statement = select(ExperienceEntryTechnologyModel).where(
            ExperienceEntryTechnologyModel.experience_entry_id == experience_id
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "ck_experience_entries_current_end_date" in message or "is_current" in message:
        return InvalidExperienceError(
            "Current experience entries must not have an end_date."
        )
    return InvalidExperienceError("Experience entry violates a database constraint.")
