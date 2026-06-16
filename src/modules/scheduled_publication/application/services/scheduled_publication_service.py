from core.background.ports.background_job_provider import BackgroundJobProvider
from modules.scheduled_publication.application.contracts.publication_job_names import (
    PUBLISH_SCHEDULED_AI_SHOWCASE_ENTRY_JOB_NAME,
    PUBLISH_SCHEDULED_ARCHITECTURE_ENTRY_JOB_NAME,
    PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME,
)
from modules.scheduled_publication.application.contracts.publication_job_payloads import (  # noqa: E501
    PublishScheduledAiShowcaseEntryJobPayload,
    PublishScheduledArchitectureEntryJobPayload,
    PublishScheduledBlogPostJobPayload,
)
from modules.scheduled_publication.application.queries.scheduled_publication_queries import (  # noqa: E501
    GetDueScheduledAiShowcaseEntriesQuery,
    GetDueScheduledArchitectureEntriesQuery,
    GetDueScheduledBlogPostsQuery,
)
from modules.scheduled_publication.application.use_cases.due_scheduled_content_query_use_cases import (  # noqa: E501
    GetDueScheduledAiShowcaseEntriesUseCase,
    GetDueScheduledArchitectureEntriesUseCase,
    GetDueScheduledBlogPostsUseCase,
)
from modules.scheduled_publication.domain.enums.scheduled_content_type import (
    ScheduledContentType,
)


class ScheduledPublicationService:
    def __init__(
        self,
        *,
        get_due_blog_posts_use_case: GetDueScheduledBlogPostsUseCase,
        get_due_architecture_entries_use_case: GetDueScheduledArchitectureEntriesUseCase,  # noqa: E501
        get_due_ai_showcase_entries_use_case: GetDueScheduledAiShowcaseEntriesUseCase,
        background_job_provider: BackgroundJobProvider,
    ) -> None:
        self._get_due_blog_posts_use_case = get_due_blog_posts_use_case
        self._get_due_architecture_entries_use_case = (
            get_due_architecture_entries_use_case
        )
        self._get_due_ai_showcase_entries_use_case = (
            get_due_ai_showcase_entries_use_case
        )
        self._background_job_provider = background_job_provider

    async def enqueue_due_publications(self, *, limit: int = 100) -> int:
        enqueued_count = 0

        due_blog_posts = await self._get_due_blog_posts_use_case.execute(
            GetDueScheduledBlogPostsQuery(limit=limit)
        )
        for item in due_blog_posts:
            await self._background_job_provider.enqueue(
                PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME,
                payload=PublishScheduledBlogPostJobPayload(
                    blog_post_id=item.content_id,
                    actor_id=item.actor_id,
                ),
            )
            enqueued_count += 1

        due_architecture_entries = (
            await self._get_due_architecture_entries_use_case.execute(
                GetDueScheduledArchitectureEntriesQuery(limit=limit)
            )
        )
        for item in due_architecture_entries:
            await self._background_job_provider.enqueue(
                PUBLISH_SCHEDULED_ARCHITECTURE_ENTRY_JOB_NAME,
                payload=PublishScheduledArchitectureEntryJobPayload(
                    architecture_entry_id=item.content_id,
                    actor_id=item.actor_id,
                ),
            )
            enqueued_count += 1

        due_ai_showcase_entries = (
            await self._get_due_ai_showcase_entries_use_case.execute(
                GetDueScheduledAiShowcaseEntriesQuery(limit=limit)
            )
        )
        for item in due_ai_showcase_entries:
            await self._background_job_provider.enqueue(
                PUBLISH_SCHEDULED_AI_SHOWCASE_ENTRY_JOB_NAME,
                payload=PublishScheduledAiShowcaseEntryJobPayload(
                    ai_showcase_entry_id=item.content_id,
                    actor_id=item.actor_id,
                ),
            )
            enqueued_count += 1

        return enqueued_count

    async def enqueue_due_publication_for_item(
        self,
        *,
        content_id,
        actor_id,
        content_type: ScheduledContentType,
    ) -> None:
        if content_type == ScheduledContentType.BLOG:
            await self._background_job_provider.enqueue(
                PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME,
                payload=PublishScheduledBlogPostJobPayload(
                    blog_post_id=content_id,
                    actor_id=actor_id,
                ),
            )
            return

        if content_type == ScheduledContentType.ARCHITECTURE:
            await self._background_job_provider.enqueue(
                PUBLISH_SCHEDULED_ARCHITECTURE_ENTRY_JOB_NAME,
                payload=PublishScheduledArchitectureEntryJobPayload(
                    architecture_entry_id=content_id,
                    actor_id=actor_id,
                ),
            )
            return

        await self._background_job_provider.enqueue(
            PUBLISH_SCHEDULED_AI_SHOWCASE_ENTRY_JOB_NAME,
            payload=PublishScheduledAiShowcaseEntryJobPayload(
                ai_showcase_entry_id=content_id,
                actor_id=actor_id,
            ),
        )
