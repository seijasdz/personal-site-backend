from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from modules.services.application.commands.service_commands import DeleteServiceCommand
from modules.services.application.exceptions.service_application_errors import (
    ServiceNotFoundError,
)
from modules.services.domain.repositories.service_repository import ServiceRepository

RepositoryFactory = Callable[[object], ServiceRepository]


class DeleteServiceUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, command: DeleteServiceCommand) -> None:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            service = await repository.get_by_id(command.service_id)
            if service is None:
                raise ServiceNotFoundError(
                    f"Service not found: {command.service_id!r}."
                )

            await repository.delete(command.service_id)
            await unit_of_work.commit()
