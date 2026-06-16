from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class PublishScheduledBlogPostJobPayload:
    blog_post_id: UUID
    actor_id: UUID

    def to_kwargs(self) -> dict[str, str]:
        return {
            "blog_post_id": str(self.blog_post_id),
            "actor_id": str(self.actor_id),
        }

    @classmethod
    def from_kwargs(
        cls,
        *,
        blog_post_id: str,
        actor_id: str,
    ) -> "PublishScheduledBlogPostJobPayload":
        return cls(blog_post_id=UUID(blog_post_id), actor_id=UUID(actor_id))


@dataclass(frozen=True)
class PublishScheduledArchitectureEntryJobPayload:
    architecture_entry_id: UUID
    actor_id: UUID

    def to_kwargs(self) -> dict[str, str]:
        return {
            "architecture_entry_id": str(self.architecture_entry_id),
            "actor_id": str(self.actor_id),
        }

    @classmethod
    def from_kwargs(
        cls,
        *,
        architecture_entry_id: str,
        actor_id: str,
    ) -> "PublishScheduledArchitectureEntryJobPayload":
        return cls(
            architecture_entry_id=UUID(architecture_entry_id),
            actor_id=UUID(actor_id),
        )


@dataclass(frozen=True)
class PublishScheduledAiShowcaseEntryJobPayload:
    ai_showcase_entry_id: UUID
    actor_id: UUID

    def to_kwargs(self) -> dict[str, str]:
        return {
            "ai_showcase_entry_id": str(self.ai_showcase_entry_id),
            "actor_id": str(self.actor_id),
        }

    @classmethod
    def from_kwargs(
        cls,
        *,
        ai_showcase_entry_id: str,
        actor_id: str,
    ) -> "PublishScheduledAiShowcaseEntryJobPayload":
        return cls(
            ai_showcase_entry_id=UUID(ai_showcase_entry_id),
            actor_id=UUID(actor_id),
        )
