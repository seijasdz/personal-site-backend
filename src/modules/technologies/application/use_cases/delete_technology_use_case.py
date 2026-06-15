from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.technologies.application.commands.technology_commands import (
    DeleteTechnologyCommand,
)
from modules.technologies.application.exceptions.technology_application_errors import (
    InvalidTechnologyOperationError,
    TechnologyNotFoundError,
)
from modules.technologies.domain.exceptions.technology_errors import (
    TechnologyAlreadyDeletedError,
)
from modules.technologies.domain.repositories.technology_repository import (
    TechnologyRepository,
)

RepositoryFactory = Callable[[object], TechnologyRepository]


class DeleteTechnologyUseCase:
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

    async def execute(self, command: DeleteTechnologyCommand) -> None:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            technology = await repository.get_by_id(command.technology_id)
            if technology is None:
                raise TechnologyNotFoundError(
                    f"Technology not found: {command.technology_id!r}."
                )

            now = self._clock.now()
            try:
                technology.soft_delete(at=now, deleted_by=command.actor_id)
            except TechnologyAlreadyDeletedError as error:
                raise InvalidTechnologyOperationError(str(error)) from error

            await repository.save(technology)
            await unit_of_work.commit()
