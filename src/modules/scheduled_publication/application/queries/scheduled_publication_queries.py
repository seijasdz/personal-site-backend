from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetDueScheduledBlogPostsQuery:
    limit: int = 100


@dataclass(frozen=True)
class GetDueScheduledArchitectureEntriesQuery:
    limit: int = 100


@dataclass(frozen=True)
class GetDueScheduledAiShowcaseEntriesQuery:
    limit: int = 100


@dataclass(frozen=True)
class PublishScheduledBlogPostCommand:
    blog_post_id: UUID
    actor_id: UUID


@dataclass(frozen=True)
class PublishScheduledArchitectureEntryCommand:
    architecture_entry_id: UUID
    actor_id: UUID


@dataclass(frozen=True)
class PublishScheduledAiShowcaseEntryCommand:
    ai_showcase_entry_id: UUID
    actor_id: UUID
