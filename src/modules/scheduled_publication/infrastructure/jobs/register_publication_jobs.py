from core.background.job_registry import JobRegistry
from core.background.types import BackgroundJobEnvelope
from modules.scheduled_publication.application.queries.scheduled_publication_queries import (  # noqa: E501
    PublishScheduledAiShowcaseEntryCommand,
    PublishScheduledArchitectureEntryCommand,
    PublishScheduledBlogPostCommand,
)
from modules.scheduled_publication.application.contracts.publication_job_names import (
    PROCESS_DUE_SCHEDULED_PUBLICATIONS_JOB_NAME,
    PUBLISH_SCHEDULED_AI_SHOWCASE_ENTRY_JOB_NAME,
    PUBLISH_SCHEDULED_ARCHITECTURE_ENTRY_JOB_NAME,
    PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME,
)
from modules.scheduled_publication.application.contracts.publication_job_payloads import (
    PublishScheduledAiShowcaseEntryJobPayload,
    PublishScheduledArchitectureEntryJobPayload,
    PublishScheduledBlogPostJobPayload,
)


async def handle_process_due_scheduled_publications_job(
    envelope: BackgroundJobEnvelope,
) -> None:
    _ = envelope
    from infra.bootstrap.scheduled_publication import (
        build_process_due_scheduled_publications_use_case,
    )

    use_case = build_process_due_scheduled_publications_use_case()
    await use_case.execute()


async def handle_publish_scheduled_blog_post_job(
    envelope: BackgroundJobEnvelope,
) -> None:
    payload = PublishScheduledBlogPostJobPayload.from_kwargs(
        blog_post_id=_require_str(envelope.data, "blog_post_id"),
        actor_id=_require_str(envelope.data, "actor_id"),
    )
    from infra.bootstrap.scheduled_publication import (
        build_publish_scheduled_blog_post_use_case,
    )

    use_case = build_publish_scheduled_blog_post_use_case()
    await use_case.execute(
        PublishScheduledBlogPostCommand(
            blog_post_id=payload.blog_post_id,
            actor_id=payload.actor_id,
        )
    )


async def handle_publish_scheduled_architecture_entry_job(
    envelope: BackgroundJobEnvelope,
) -> None:
    payload = PublishScheduledArchitectureEntryJobPayload.from_kwargs(
        architecture_entry_id=_require_str(envelope.data, "architecture_entry_id"),
        actor_id=_require_str(envelope.data, "actor_id"),
    )
    from infra.bootstrap.scheduled_publication import (
        build_publish_scheduled_architecture_entry_use_case,
    )

    use_case = build_publish_scheduled_architecture_entry_use_case()
    await use_case.execute(
        PublishScheduledArchitectureEntryCommand(
            architecture_entry_id=payload.architecture_entry_id,
            actor_id=payload.actor_id,
        )
    )


async def handle_publish_scheduled_ai_showcase_entry_job(
    envelope: BackgroundJobEnvelope,
) -> None:
    payload = PublishScheduledAiShowcaseEntryJobPayload.from_kwargs(
        ai_showcase_entry_id=_require_str(envelope.data, "ai_showcase_entry_id"),
        actor_id=_require_str(envelope.data, "actor_id"),
    )
    from infra.bootstrap.scheduled_publication import (
        build_publish_scheduled_ai_showcase_entry_use_case,
    )

    use_case = build_publish_scheduled_ai_showcase_entry_use_case()
    await use_case.execute(
        PublishScheduledAiShowcaseEntryCommand(
            ai_showcase_entry_id=payload.ai_showcase_entry_id,
            actor_id=payload.actor_id,
        )
    )


def register_publication_jobs(registry: JobRegistry) -> None:
    registry.register(
        PROCESS_DUE_SCHEDULED_PUBLICATIONS_JOB_NAME,
        handle_process_due_scheduled_publications_job,
    )
    registry.register(
        PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME,
        handle_publish_scheduled_blog_post_job,
    )
    registry.register(
        PUBLISH_SCHEDULED_ARCHITECTURE_ENTRY_JOB_NAME,
        handle_publish_scheduled_architecture_entry_job,
    )
    registry.register(
        PUBLISH_SCHEDULED_AI_SHOWCASE_ENTRY_JOB_NAME,
        handle_publish_scheduled_ai_showcase_entry_job,
    )


def _require_str(
    data: dict[str, str | int | float | bool | None],
    key: str,
) -> str:
    value = data.get(key)
    if not isinstance(value, str):
        raise ValueError(f"Job payload field {key!r} must be a string.")
    return value
