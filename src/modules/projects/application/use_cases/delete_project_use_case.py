from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.projects.application.commands.project_commands import DeleteProjectCommand
from modules.projects.application.exceptions.project_application_errors import (
    InvalidProjectOperationError,
    ProjectNotFoundError,
)
from modules.projects.domain.exceptions.project_errors import ProjectAlreadyDeletedError
from modules.projects.domain.repositories.project_repository import ProjectRepository

RepositoryFactory = Callable[[object], ProjectRepository]


class DeleteProjectUseCase:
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

    async def execute(self, command: DeleteProjectCommand) -> None:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            project = await repository.get_by_id(command.project_id)
            if project is None:
                raise ProjectNotFoundError(
                    f"Project not found: {command.project_id!r}."
                )

            now = self._clock.now()
            try:
                project.soft_delete(at=now, deleted_by=command.actor_id)
            except ProjectAlreadyDeletedError as error:
                raise InvalidProjectOperationError(str(error)) from error

            await repository.save(project)
            await unit_of_work.commit()
