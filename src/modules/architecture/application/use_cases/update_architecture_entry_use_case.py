from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.architecture.application.commands.architecture_entry_commands import (
    UpdateArchitectureEntryCommand,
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
from modules.architecture.application.slug_resolution import (
    resolve_architecture_entry_slug,
)
from modules.architecture.application.use_cases.reference_validation import (
    validate_architecture_entry_references,
)
from modules.architecture.domain.exceptions.architecture_errors import (
    ArchitectureEntryAlreadyDeletedError,
    DuplicateArchitectureTechnologyError,
    DuplicateRelatedArchitectureEntryError,
    InvalidArchitectureEntryError,
    SelfRelatedArchitectureEntryError,
)
from modules.architecture.domain.repositories.architecture_entry_repository import (
    ArchitectureEntryRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)
from modules.media.application.publish_referenced_media import (
    publish_cover_media_for_published_content,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], ArchitectureEntryRepository]


class UpdateArchitectureEntryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        media_asset_existence_port: MediaAssetExistencePort,
        technology_existence_port: TechnologyExistencePort,
        media_publication_port: MediaPublicationPort,
        slug_service: SlugService | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._media_asset_existence_port = media_asset_existence_port
        self._technology_existence_port = technology_existence_port
        self._media_publication_port = media_publication_port
        self._slug_service = slug_service or DefaultSlugService()
        self._clock = clock or SystemClock()

    async def execute(
        self,
        command: UpdateArchitectureEntryCommand,
    ) -> ArchitectureEntryResult:
        slug = resolve_architecture_entry_slug(
            title=command.title,
            slug=command.slug,
            slug_service=self._slug_service,
        )

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            architecture_entry = await repository.get_by_id(
                command.architecture_entry_id)
            if architecture_entry is None:
                raise ArchitectureEntryNotFoundError(
                    "Architecture entry not found: "
                    f"{command.architecture_entry_id!r}."
                )

            await validate_architecture_entry_references(
                architecture_entry_id=architecture_entry.id,
                cover_media_id=command.cover_media_id,
                technologies=command.technologies,
                related_entries=command.related_entries,
                architecture_entry_repository=repository,
                media_asset_existence_port=self._media_asset_existence_port,
                technology_existence_port=self._technology_existence_port,
            )

            now = self._clock.now()
            try:
                architecture_entry.update(
                    title=command.title,
                    slug=slug.value,
                    summary=command.summary,
                    content=command.content,
                    is_featured=command.is_featured,
                    updated_by=command.actor_id,
                    updated_at=now,
                    seo_meta=ArchitectureApplicationMapper.resolve_seo_meta(
                        command.seo_meta
                    ),
                    publish_at=command.publish_at,
                    cover_media_id=command.cover_media_id,
                    technologies=ArchitectureApplicationMapper.to_technology_links(
                        command.technologies
                    ),
                    related_entries=ArchitectureApplicationMapper.to_related_entry_links(  # noqa: E501
                        command.related_entries
                    ),
                )
            except (
                InvalidArchitectureEntryError,
                ArchitectureEntryAlreadyDeletedError,
                DuplicateArchitectureTechnologyError,
                DuplicateRelatedArchitectureEntryError,
                SelfRelatedArchitectureEntryError,
            ) as error:
                raise InvalidArchitectureEntryOperationError(str(error)) from error

            await repository.save(architecture_entry)
            await publish_cover_media_for_published_content(
                media_publication_port=self._media_publication_port,
                session=unit_of_work.session,
                cover_media_id=architecture_entry.cover_media_id,
                publication_status=architecture_entry.publication_status,
            )
            await unit_of_work.commit()

        return ArchitectureApplicationMapper.to_architecture_entry_result(
            architecture_entry
        )
