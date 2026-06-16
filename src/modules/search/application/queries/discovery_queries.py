from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class GetRelatedProjectsQuery:
    project_id: UUID
    limit: int = 5


@dataclass(frozen=True)
class GetRelatedBlogPostsQuery:
    blog_post_id: UUID
    limit: int = 5


@dataclass(frozen=True)
class GetRelatedArchitectureEntriesQuery:
    architecture_entry_id: UUID
    limit: int = 5


@dataclass(frozen=True)
class GetRelatedAiShowcaseEntriesQuery:
    ai_showcase_entry_id: UUID
    limit: int = 5
