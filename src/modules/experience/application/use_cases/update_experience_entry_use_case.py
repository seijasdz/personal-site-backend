from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.experience.application.commands.experience_commands import (
    UpdateExperienceEntryCommand,
)
from modules.experience.application.dto.experience_results import ExperienceEntryResult
from modules.experience.application.exceptions.experience_application_errors import (
    ExperienceNotFoundError,
    InvalidExperienceOperationError,
)
from modules.experience.application.mappers.experience_application_mapper import (
    ExperienceApplicationMapper,
)
from modules.experience.application.use_cases.reference_validation import (
    validate_experience_references,
)
from modules.experience.domain.exceptions.experience_errors import (
    InvalidExperienceError,
)
from modules.experience.domain.repositories.experience_entry_repository import (
    ExperienceEntryRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)

RepositoryFactory = Callable[[object], ExperienceEntryRepository]


class UpdateExperienceEntryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        media_asset_existence_port: MediaAssetExistencePort,
        technology_existence_port: TechnologyExistencePort,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._media_asset_existence_port = media_asset_existence_port
        self._technology_existence_port = technology_existence_port
        self._clock = clock or SystemClock()

    async def execute(
        self,
        command: UpdateExperienceEntryCommand,
    ) -> ExperienceEntryResult:
        await validate_experience_references(
            logo_media_id=command.logo_media_id,
            technologies=command.technologies,
            media_asset_existence_port=self._media_asset_existence_port,
            technology_existence_port=self._technology_existence_port,
        )

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            entry = await repository.get_by_id(command.experience_id)
            if entry is None:
                raise ExperienceNotFoundError(
                    f"Experience entry not found: {command.experience_id!r}."
                )

            now = self._clock.now()
            try:
                entry.update(
                    company=command.company,
                    company_url=command.company_url,
                    position=command.position,
                    description=command.description,
                    start_date=command.start_date,
                    end_date=command.end_date,
                    is_current=command.is_current,
                    display_order=command.display_order,
                    logo_media_id=command.logo_media_id,
                    technologies=ExperienceApplicationMapper.to_technology_links(
                        command.technologies
                    ),
                    updated_by=command.actor_id,
                    updated_at=now,
                )
            except InvalidExperienceError as error:
                raise InvalidExperienceOperationError(str(error)) from error

            await repository.save(entry)
            await unit_of_work.commit()

        return ExperienceApplicationMapper.to_experience_result(entry)
