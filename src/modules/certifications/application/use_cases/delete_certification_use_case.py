from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from modules.certifications.application.commands.certification_commands import (
    DeleteCertificationCommand,
)
from modules.certifications.application.exceptions.certification_application_errors import (  # noqa: E501
    CertificationNotFoundError,
)
from modules.certifications.domain.repositories.certification_repository import (
    CertificationRepository,
)

RepositoryFactory = Callable[[object], CertificationRepository]


class DeleteCertificationUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, command: DeleteCertificationCommand) -> None:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            certification = await repository.get_by_id(command.certification_id)
            if certification is None:
                raise CertificationNotFoundError(
                    f"Certification not found: {command.certification_id!r}."
                )

            await repository.delete(command.certification_id)
            await unit_of_work.commit()
