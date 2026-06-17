from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.configuration.application.commands.configuration_commands import (
    UpdateSiteSettingsCommand,
)
from modules.configuration.application.dto.configuration_results import (
    SiteSettingsResult,
)
from modules.configuration.application.exceptions.configuration_application_errors import (  # noqa: E501
    InvalidSiteSettingsOperationError,
)
from modules.configuration.application.mappers.configuration_application_mapper import (
    ConfigurationApplicationMapper,
)
from modules.configuration.application.use_cases.reference_validation import (
    validate_site_settings_media_references,
)
from modules.configuration.domain.entities.site_settings import SiteSettings
from modules.configuration.domain.exceptions.configuration_errors import (
    InvalidSiteSettingsError,
)
from modules.configuration.domain.repositories.configuration_repositories import (
    SiteSettingsRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)

RepositoryFactory = Callable[[object], SiteSettingsRepository]


class UpdateSiteSettingsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        media_asset_existence_port: MediaAssetExistencePort,
        media_publication_port: MediaPublicationPort,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._media_asset_existence_port = media_asset_existence_port
        self._media_publication_port = media_publication_port
        self._clock = clock or SystemClock()

    async def execute(self, command: UpdateSiteSettingsCommand) -> SiteSettingsResult:
        await validate_site_settings_media_references(
            logo_media_id=command.logo_media_id,
            site_owner_media_id=command.site_owner_media_id,
            media_asset_existence_port=self._media_asset_existence_port,
        )

        now = self._clock.now()
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            site_settings = await repository.get()
            try:
                if site_settings is None:
                    site_settings = SiteSettings.create(
                        site_name=command.site_name,
                        site_description=command.site_description,
                        site_url=command.site_url,
                        logo_media_id=command.logo_media_id,
                        site_owner_media_id=command.site_owner_media_id,
                        owner_links=command.owner_links,
                        default_seo=command.default_seo,
                        created_at=now,
                    )
                else:
                    site_settings.update(
                        site_name=command.site_name,
                        site_description=command.site_description,
                        site_url=command.site_url,
                        logo_media_id=command.logo_media_id,
                        site_owner_media_id=command.site_owner_media_id,
                        owner_links=command.owner_links,
                        default_seo=command.default_seo,
                        updated_at=now,
                    )
            except InvalidSiteSettingsError as error:
                raise InvalidSiteSettingsOperationError(str(error)) from error

            await repository.save(site_settings)
            await self._media_publication_port.publish_referenced_media_in_session(
                unit_of_work.session,
                command.logo_media_id,
            )
            await self._media_publication_port.publish_referenced_media_in_session(
                unit_of_work.session,
                command.site_owner_media_id,
            )
            await unit_of_work.commit()

        return ConfigurationApplicationMapper.to_site_settings_result(site_settings)
