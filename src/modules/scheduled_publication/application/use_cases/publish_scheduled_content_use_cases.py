from dataclasses import dataclass

from modules.ai.application.commands.ai_showcase_entry_commands import (
    PublishAiShowcaseEntryCommand,
)
from modules.ai.application.dto.ai_showcase_entry_results import AiShowcaseEntryResult
from modules.ai.application.use_cases.publish_ai_showcase_entry_use_case import (
    PublishAiShowcaseEntryUseCase,
)
from modules.architecture.application.commands.architecture_entry_commands import (
    PublishArchitectureEntryCommand,
)
from modules.architecture.application.dto.architecture_entry_results import (
    ArchitectureEntryResult,
)
from modules.architecture.application.use_cases.publish_architecture_entry_use_case import (  # noqa: E501
    PublishArchitectureEntryUseCase,
)
from modules.blog.application.commands.blog_post_commands import PublishBlogPostCommand
from modules.blog.application.dto.blog_post_results import BlogPostResult
from modules.blog.application.use_cases.publish_blog_post_use_case import (
    PublishBlogPostUseCase,
)
from modules.scheduled_publication.application.queries.scheduled_publication_queries import (  # noqa: E501
    PublishScheduledAiShowcaseEntryCommand,
    PublishScheduledArchitectureEntryCommand,
    PublishScheduledBlogPostCommand,
)


class PublishScheduledBlogPostUseCase:
    def __init__(
        self,
        *,
        publish_blog_post_use_case: PublishBlogPostUseCase,
    ) -> None:
        self._publish_blog_post_use_case = publish_blog_post_use_case

    async def execute(
        self,
        command: PublishScheduledBlogPostCommand,
    ) -> BlogPostResult:
        return await self._publish_blog_post_use_case.execute(
            PublishBlogPostCommand(
                blog_post_id=command.blog_post_id,
                actor_id=command.actor_id,
            )
        )


class PublishScheduledArchitectureEntryUseCase:
    def __init__(
        self,
        *,
        publish_architecture_entry_use_case: PublishArchitectureEntryUseCase,
    ) -> None:
        self._publish_architecture_entry_use_case = publish_architecture_entry_use_case

    async def execute(
        self,
        command: PublishScheduledArchitectureEntryCommand,
    ) -> ArchitectureEntryResult:
        return await self._publish_architecture_entry_use_case.execute(
            PublishArchitectureEntryCommand(
                architecture_entry_id=command.architecture_entry_id,
                actor_id=command.actor_id,
            )
        )


class PublishScheduledAiShowcaseEntryUseCase:
    def __init__(
        self,
        *,
        publish_ai_showcase_entry_use_case: PublishAiShowcaseEntryUseCase,
    ) -> None:
        self._publish_ai_showcase_entry_use_case = publish_ai_showcase_entry_use_case

    async def execute(
        self,
        command: PublishScheduledAiShowcaseEntryCommand,
    ) -> AiShowcaseEntryResult:
        return await self._publish_ai_showcase_entry_use_case.execute(
            PublishAiShowcaseEntryCommand(
                ai_showcase_entry_id=command.ai_showcase_entry_id,
                actor_id=command.actor_id,
            )
        )


@dataclass(frozen=True)
class ProcessDueScheduledPublicationsResult:
    enqueued_count: int
