from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.events.event_dispatcher import EventDispatcher
from core.security.clock import Clock, SystemClock
from modules.ai.application.commands.ai_showcase_entry_commands import (
    PublishAiShowcaseEntryCommand,
)
from modules.ai.application.dto.ai_showcase_entry_results import (
    AiShowcaseEntryResult,
)
from modules.ai.application.exceptions.ai_showcase_application_errors import (  # noqa: E501
    AiShowcaseEntryNotFoundError,
    InvalidAiShowcaseEntryOperationError,
)
from modules.ai.application.mappers.ai_showcase_application_mapper import (
    AiShowcaseApplicationMapper,
)
from modules.ai.domain.events.ai_showcase_events import (
    AiShowcaseEntryPublishedEvent,
)
from modules.ai.domain.exceptions.ai_showcase_errors import (
    AiShowcaseEntryAlreadyDeletedError,
    InvalidAiShowcaseEntryError,
)
from modules.ai.domain.repositories.ai_showcase_entry_repository import (
    AiShowcaseEntryRepository,
)
from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)

RepositoryFactory = Callable[[object], AiShowcaseEntryRepository]


class PublishAiShowcaseEntryUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        event_dispatcher: EventDispatcher,
        media_publication_port: MediaPublicationPort,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._event_dispatcher = event_dispatcher
        self._media_publication_port = media_publication_port
        self._clock = clock or SystemClock()

    async def execute(
        self,
        command: PublishAiShowcaseEntryCommand,
    ) -> AiShowcaseEntryResult:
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
                ai_showcase_entry.publish(updated_by=command.actor_id, updated_at=now)
            except (InvalidAiShowcaseEntryError, AiShowcaseEntryAlreadyDeletedError) as error:  # noqa: E501
                raise InvalidAiShowcaseEntryOperationError(str(error)) from error

            await repository.save(ai_showcase_entry)
            await self._media_publication_port.publish_referenced_media_in_session(
                unit_of_work.session,
                ai_showcase_entry.cover_media_id,
            )
            await unit_of_work.commit()

        await self._event_dispatcher.dispatch(
            AiShowcaseEntryPublishedEvent(
                ai_showcase_entry_id=ai_showcase_entry.id,
                slug=ai_showcase_entry.slug,
            )
        )

        return AiShowcaseApplicationMapper.to_ai_showcase_entry_result(
            ai_showcase_entry
        )
