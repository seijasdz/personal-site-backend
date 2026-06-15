import inspect

from core.events.domain_event import DomainEvent
from core.events.event_dispatcher import EventDispatcher, EventHandler


class InProcessEventDispatcher(EventDispatcher):
    def __init__(self) -> None:
        self._handlers: dict[type[DomainEvent], list[EventHandler]] = {}

    def register(
        self,
        event_type: type[DomainEvent],
        handler: EventHandler,
    ) -> None:
        self._handlers.setdefault(event_type, []).append(handler)

    async def dispatch(self, event: DomainEvent) -> None:
        for handler in self._handlers.get(type(event), []):
            result = handler(event)
            if inspect.isawaitable(result):
                await result
