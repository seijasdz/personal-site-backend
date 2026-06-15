from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.architecture.application.commands.architecture_entry_commands import (
    DeleteArchitectureEntryCommand,
)
from modules.architecture.application.exceptions.architecture_application_errors import (  # noqa: E501
    ArchitectureEntryNotFoundError,
    InvalidArchitectureEntryOperationError,
)
from modules.architecture.domain.exceptions.architecture_errors import (
    ArchitectureEntryAlreadyDeletedError,
)
from modules.architecture.domain.repositories.architecture_entry_repository import (
    ArchitectureEntryRepository,
)

RepositoryFactory = Callable[[object], ArchitectureEntryRepository]


class DeleteArchitectureEntryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._clock = clock or SystemClock()

    async def execute(self, command: DeleteArchitectureEntryCommand) -> None:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            architecture_entry = await repository.get_by_id(
                command.architecture_entry_id)
            if architecture_entry is None:
                raise ArchitectureEntryNotFoundError(
                    "Architecture entry not found: "
                    f"{command.architecture_entry_id!r}."
                )

            now = self._clock.now()
            try:
                architecture_entry.soft_delete(at=now, deleted_by=command.actor_id)
            except ArchitectureEntryAlreadyDeletedError as error:
                raise InvalidArchitectureEntryOperationError(str(error)) from error

            await repository.save(architecture_entry)
            await unit_of_work.commit()
