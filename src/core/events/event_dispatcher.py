from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable

from core.events.domain_event import DomainEvent

EventHandler = Callable[[DomainEvent], Awaitable[None] | None]


class EventDispatcher(ABC):
    @abstractmethod
    def register(
        self,
        event_type: type[DomainEvent],
        handler: EventHandler,
    ) -> None: ...

    @abstractmethod
    async def dispatch(self, event: DomainEvent) -> None: ...
