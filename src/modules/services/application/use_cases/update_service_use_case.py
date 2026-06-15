from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.services.application.commands.service_commands import UpdateServiceCommand
from modules.services.application.dto.service_results import ServiceResult
from modules.services.application.exceptions.service_application_errors import (
    InvalidServiceOperationError,
    ServiceNotFoundError,
)
from modules.services.application.mappers.service_application_mapper import (
    ServiceApplicationMapper,
)
from modules.services.application.slug_resolution import resolve_service_slug
from modules.services.domain.exceptions.service_errors import InvalidServiceError
from modules.services.domain.repositories.service_repository import ServiceRepository
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], ServiceRepository]


class UpdateServiceUseCase:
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

    async def execute(self, command: UpdateServiceCommand) -> ServiceResult:
        slug = resolve_service_slug(
            title=command.title,
            slug=command.slug,
            slug_service=self._slug_service,
        )

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            service = await repository.get_by_id(command.service_id)
            if service is None:
                raise ServiceNotFoundError(
                    f"Service not found: {command.service_id!r}."
                )

            now = self._clock.now()
            try:
                service.update(
                    title=command.title,
                    slug=slug.value,
                    summary=command.summary,
                    description=command.description,
                    icon_key=command.icon_key,
                    display_order=command.display_order,
                    is_active=command.is_active,
                    updated_by=command.actor_id,
                    updated_at=now,
                )
            except InvalidServiceError as error:
                raise InvalidServiceOperationError(str(error)) from error

            await repository.save(service)
            await unit_of_work.commit()

        return ServiceApplicationMapper.to_service_result(service)
