from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from modules.experience.application.commands.experience_commands import (
    DeleteExperienceEntryCommand,
)
from modules.experience.application.exceptions.experience_application_errors import (
    ExperienceNotFoundError,
)
from modules.experience.domain.repositories.experience_entry_repository import (
    ExperienceEntryRepository,
)

RepositoryFactory = Callable[[object], ExperienceEntryRepository]


class DeleteExperienceEntryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, command: DeleteExperienceEntryCommand) -> None:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            entry = await repository.get_by_id(command.experience_id)
            if entry is None:
                raise ExperienceNotFoundError(
                    f"Experience entry not found: {command.experience_id!r}."
                )

            await repository.delete(command.experience_id)
            await unit_of_work.commit()
