from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from core.uuid7 import uuid7
from modules.ai.application.commands.ai_showcase_entry_commands import (
    CreateAiShowcaseEntryCommand,
)
from modules.ai.application.dto.ai_showcase_entry_results import (
    AiShowcaseEntryResult,
)
from modules.ai.application.exceptions.ai_showcase_application_errors import (  # noqa: E501
    InvalidAiShowcaseEntryOperationError,
)
from modules.ai.application.mappers.ai_showcase_application_mapper import (
    AiShowcaseApplicationMapper,
)
from modules.ai.application.slug_resolution import (
    resolve_ai_showcase_entry_slug,
)
from modules.ai.application.use_cases.reference_validation import (
    validate_ai_showcase_entry_references,
)
from modules.ai.domain.entities.ai_showcase_entry import AiShowcaseEntry
from modules.ai.domain.exceptions.ai_showcase_errors import (
    DuplicateAiShowcaseTechnologyError,
    DuplicateRelatedAiShowcaseEntryError,
    InvalidAiShowcaseEntryError,
    SelfRelatedAiShowcaseEntryError,
)
from modules.ai.domain.repositories.ai_showcase_entry_repository import (
    AiShowcaseEntryRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], AiShowcaseEntryRepository]


class CreateAiShowcaseEntryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        media_asset_existence_port: MediaAssetExistencePort,
        technology_existence_port: TechnologyExistencePort,
        slug_service: SlugService | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._media_asset_existence_port = media_asset_existence_port
        self._technology_existence_port = technology_existence_port
        self._slug_service = slug_service or DefaultSlugService()
        self._clock = clock or SystemClock()

    async def execute(
        self,
        command: CreateAiShowcaseEntryCommand,
    ) -> AiShowcaseEntryResult:
        slug = resolve_ai_showcase_entry_slug(
            title=command.title,
            slug=command.slug,
            slug_service=self._slug_service,
        )
        entry_id = uuid7()
        now = self._clock.now()

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)

            await validate_ai_showcase_entry_references(
                ai_showcase_entry_id=entry_id,
                cover_media_id=command.cover_media_id,
                technologies=command.technologies,
                related_entries=command.related_entries,
                ai_showcase_entry_repository=repository,
                media_asset_existence_port=self._media_asset_existence_port,
                technology_existence_port=self._technology_existence_port,
            )

            try:
                ai_showcase_entry = AiShowcaseEntry.create(
                    id=entry_id,
                    title=command.title,
                    slug=slug.value,
                    summary=command.summary,
                    content=command.content,
                    created_by=command.actor_id,
                    created_at=now,
                    seo_meta=AiShowcaseApplicationMapper.resolve_seo_meta(
                        command.seo_meta
                    ),
                    publish_at=command.publish_at,
                    cover_media_id=command.cover_media_id,
                    technologies=AiShowcaseApplicationMapper.to_technology_links(
                        command.technologies
                    ),
                    related_entries=AiShowcaseApplicationMapper.to_related_entry_links(  # noqa: E501
                        command.related_entries
                    ),
                )
            except (
                InvalidAiShowcaseEntryError,
                DuplicateAiShowcaseTechnologyError,
                DuplicateRelatedAiShowcaseEntryError,
                SelfRelatedAiShowcaseEntryError,
            ) as error:
                raise InvalidAiShowcaseEntryOperationError(str(error)) from error

            await repository.save(ai_showcase_entry)
            await unit_of_work.commit()

        return AiShowcaseApplicationMapper.to_ai_showcase_entry_result(
            ai_showcase_entry
        )
