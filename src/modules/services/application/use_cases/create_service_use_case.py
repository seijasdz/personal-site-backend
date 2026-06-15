from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from core.uuid7 import uuid7
from modules.services.application.commands.service_commands import CreateServiceCommand
from modules.services.application.dto.service_results import ServiceResult
from modules.services.application.exceptions.service_application_errors import (
    InvalidServiceOperationError,
)
from modules.services.application.mappers.service_application_mapper import (
    ServiceApplicationMapper,
)
from modules.services.application.slug_resolution import resolve_service_slug
from modules.services.domain.entities.service import Service
from modules.services.domain.exceptions.service_errors import InvalidServiceError
from modules.services.domain.repositories.service_repository import ServiceRepository
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], ServiceRepository]


class CreateServiceUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        slug_service: SlugService | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._slug_service = slug_service or DefaultSlugService()
        self._clock = clock or SystemClock()

    async def execute(self, command: CreateServiceCommand) -> ServiceResult:
        slug = resolve_service_slug(
            title=command.title,
            slug=command.slug,
            slug_service=self._slug_service,
        )

        now = self._clock.now()
        try:
            service = Service.create(
                id=uuid7(),
                title=command.title,
                slug=slug.value,
                summary=command.summary,
                description=command.description,
                icon_key=command.icon_key,
                display_order=command.display_order,
                is_active=command.is_active,
                created_by=command.actor_id,
                created_at=now,
            )
        except InvalidServiceError as error:
            raise InvalidServiceOperationError(str(error)) from error

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            await repository.save(service)
            await unit_of_work.commit()

        return ServiceApplicationMapper.to_service_result(service)
