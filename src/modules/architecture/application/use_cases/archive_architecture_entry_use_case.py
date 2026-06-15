from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.events.event_dispatcher import EventDispatcher
from core.security.clock import Clock, SystemClock
from modules.architecture.application.commands.architecture_entry_commands import (
    ArchiveArchitectureEntryCommand,
)
from modules.architecture.application.dto.architecture_entry_results import (
    ArchitectureEntryResult,
)
from modules.architecture.application.exceptions.architecture_application_errors import (  # noqa: E501
    ArchitectureEntryNotFoundError,
    InvalidArchitectureEntryOperationError,
)
from modules.architecture.application.mappers.architecture_application_mapper import (
    ArchitectureApplicationMapper,
)
from modules.architecture.domain.events.architecture_events import (
    ArchitectureEntryArchivedEvent,
)
from modules.architecture.domain.exceptions.architecture_errors import (
    ArchitectureEntryAlreadyDeletedError,
    InvalidArchitectureEntryError,
)
from modules.architecture.domain.repositories.architecture_entry_repository import (
    ArchitectureEntryRepository,
)

RepositoryFactory = Callable[[object], ArchitectureEntryRepository]


class ArchiveArchitectureEntryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        event_dispatcher: EventDispatcher,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._event_dispatcher = event_dispatcher
        self._clock = clock or SystemClock()

    async def execute(
        self,
        command: ArchiveArchitectureEntryCommand,
    ) -> ArchitectureEntryResult:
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
                architecture_entry.archive(updated_by=command.actor_id, updated_at=now)
            except (InvalidArchitectureEntryError, ArchitectureEntryAlreadyDeletedError) as error:  # noqa: E501
                raise InvalidArchitectureEntryOperationError(str(error)) from error

            await repository.save(architecture_entry)
            await unit_of_work.commit()

        await self._event_dispatcher.dispatch(
            ArchitectureEntryArchivedEvent(
                architecture_entry_id=architecture_entry.id,
                slug=architecture_entry.slug,
            )
        )

        return ArchitectureApplicationMapper.to_architecture_entry_result(
            architecture_entry
        )
