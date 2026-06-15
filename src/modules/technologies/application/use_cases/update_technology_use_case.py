from __future__ import annotations

from collections.abc import Callable
from uuid import UUID

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.commands.technology_commands import (
    UpdateTechnologyCommand,
)
from modules.technologies.application.dto.technology_results import TechnologyResult
from modules.technologies.application.exceptions.technology_application_errors import (
    InvalidTechnologyOperationError,
    MediaReferenceNotFoundError,
    TechnologyNotFoundError,
)
from modules.technologies.application.mappers.technology_application_mapper import (
    TechnologyApplicationMapper,
)
from modules.technologies.application.slug_resolution import resolve_technology_slug
from modules.technologies.domain.exceptions.technology_errors import (
    InvalidTechnologyError,
    TechnologyAlreadyDeletedError,
)
from modules.technologies.domain.repositories.technology_repository import (
    TechnologyRepository,
)
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], TechnologyRepository]


class UpdateTechnologyUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        media_asset_existence_port: MediaAssetExistencePort,
        slug_service: SlugService | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._media_asset_existence_port = media_asset_existence_port
        self._slug_service = slug_service or DefaultSlugService()
        self._clock = clock or SystemClock()

    async def execute(self, command: UpdateTechnologyCommand) -> TechnologyResult:
        slug = resolve_technology_slug(
            name=command.name,
            slug=command.slug,
            slug_service=self._slug_service,
        )
        await self._validate_media_reference(command.icon_media_id)

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            technology = await repository.get_by_id(command.technology_id)
            if technology is None:
                raise TechnologyNotFoundError(
                    f"Technology not found: {command.technology_id!r}."
                )

            now = self._clock.now()
            try:
                technology.update(
                    name=command.name,
                    slug=slug.value,
                    category=command.category,
                    updated_by=command.actor_id,
                    updated_at=now,
                    description=command.description,
                    website=command.website,
                    icon_media_id=command.icon_media_id,
                )
            except (InvalidTechnologyError, TechnologyAlreadyDeletedError) as error:
                raise InvalidTechnologyOperationError(str(error)) from error

            await repository.save(technology)
            await unit_of_work.commit()

        return TechnologyApplicationMapper.to_technology_result(technology)

    async def _validate_media_reference(self, icon_media_id: UUID | None) -> None:
        if icon_media_id is None:
            return
        if not await self._media_asset_existence_port.exists(icon_media_id):
            raise MediaReferenceNotFoundError("Referenced media asset was not found.")
