from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.configuration.application.commands.configuration_commands import (
    UpdateHomeConfigCommand,
)
from modules.configuration.application.dto.configuration_results import (
    HomeConfigResult,
)
from modules.configuration.application.exceptions.configuration_application_errors import (  # noqa: E501
    InvalidHomeConfigOperationError,
)
from modules.configuration.application.mappers.configuration_application_mapper import (
    ConfigurationApplicationMapper,
)
from modules.configuration.domain.entities.home_config import HomeConfig
from modules.configuration.domain.exceptions.configuration_errors import (
    InvalidCallToActionError,
    InvalidHomeConfigError,
)
from modules.configuration.domain.repositories.configuration_repositories import (
    HomeConfigRepository,
)

RepositoryFactory = Callable[[object], HomeConfigRepository]


class UpdateHomeConfigUseCase:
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

    async def execute(self, command: UpdateHomeConfigCommand) -> HomeConfigResult:
        now = self._clock.now()
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            home_config = await repository.get()
            try:
                if home_config is None:
                    home_config = HomeConfig.create(
                        hero_title=command.hero_title,
                        hero_subtitle=command.hero_subtitle,
                        hero_primary_cta=command.hero_primary_cta,
                        hero_secondary_cta=command.hero_secondary_cta,
                        featured_projects_limit=command.featured_projects_limit,
                        featured_posts_limit=command.featured_posts_limit,
                        created_at=now,
                    )
                else:
                    home_config.update(
                        hero_title=command.hero_title,
                        hero_subtitle=command.hero_subtitle,
                        hero_primary_cta=command.hero_primary_cta,
                        hero_secondary_cta=command.hero_secondary_cta,
                        featured_projects_limit=command.featured_projects_limit,
                        featured_posts_limit=command.featured_posts_limit,
                        updated_at=now,
                    )
            except (InvalidHomeConfigError, InvalidCallToActionError) as error:
                raise InvalidHomeConfigOperationError(str(error)) from error

            await repository.save(home_config)
            await unit_of_work.commit()

        return ConfigurationApplicationMapper.to_home_config_result(home_config)
