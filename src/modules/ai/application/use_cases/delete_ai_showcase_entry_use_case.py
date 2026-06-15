from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.ai.application.commands.ai_showcase_entry_commands import (
    DeleteAiShowcaseEntryCommand,
)
from modules.ai.application.exceptions.ai_showcase_application_errors import (  # noqa: E501
    AiShowcaseEntryNotFoundError,
    InvalidAiShowcaseEntryOperationError,
)
from modules.ai.domain.exceptions.ai_showcase_errors import (
    AiShowcaseEntryAlreadyDeletedError,
)
from modules.ai.domain.repositories.ai_showcase_entry_repository import (
    AiShowcaseEntryRepository,
)

RepositoryFactory = Callable[[object], AiShowcaseEntryRepository]


class DeleteAiShowcaseEntryUseCase:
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

    async def execute(self, command: DeleteAiShowcaseEntryCommand) -> None:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            ai_showcase_entry = await repository.get_by_id(
                command.ai_showcase_entry_id)
            if ai_showcase_entry is None:
                raise AiShowcaseEntryNotFoundError(
                    "AI showcase entry not found: "
                    f"{command.ai_showcase_entry_id!r}."
                )

            now = self._clock.now()
            try:
                ai_showcase_entry.soft_delete(at=now, deleted_by=command.actor_id)
            except AiShowcaseEntryAlreadyDeletedError as error:
                raise InvalidAiShowcaseEntryOperationError(str(error)) from error

            await repository.save(ai_showcase_entry)
            await unit_of_work.commit()
