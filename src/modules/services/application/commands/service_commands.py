from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class CreateServiceCommand:
    title: str
    summary: str
    description: str
    icon_key: str
    display_order: int
    is_active: bool
    actor_id: UUID
    slug: str | None = None


@dataclass(frozen=True)
class UpdateServiceCommand:
    service_id: UUID
    title: str
    summary: str
    description: str
    icon_key: str
    display_order: int
    is_active: bool
    actor_id: UUID
    slug: str | None = None


@dataclass(frozen=True)
class DeleteServiceCommand:
    service_id: UUID
    actor_id: UUID
