from dataclasses import dataclass

import pytest

from core.events.domain_event import DomainEvent
from infra.events.in_process_event_dispatcher import InProcessEventDispatcher


@dataclass(frozen=True, kw_only=True)
class AnotherSampleDomainEvent(DomainEvent):
    code: int


@dataclass(frozen=True, kw_only=True)
class SampleDomainEvent(DomainEvent):
    message: str


@pytest.mark.asyncio
async def test_dispatch_routes_to_matching_event_type_only() -> None:
    dispatcher = InProcessEventDispatcher()
    sample_calls: list[str] = []
    other_calls: list[int] = []

    def sample_handler(event: DomainEvent) -> None:
        assert isinstance(event, SampleDomainEvent)
        sample_calls.append(event.message)

    def other_handler(event: DomainEvent) -> None:
        assert isinstance(event, AnotherSampleDomainEvent)
        other_calls.append(event.code)

    dispatcher.register(SampleDomainEvent, sample_handler)
    dispatcher.register(AnotherSampleDomainEvent, other_handler)

    await dispatcher.dispatch(SampleDomainEvent(message="hello"))
    await dispatcher.dispatch(AnotherSampleDomainEvent(code=42))

    assert sample_calls == ["hello"]
    assert other_calls == [42]


@pytest.mark.asyncio
async def test_dispatch_stops_when_async_handler_raises() -> None:
    dispatcher = InProcessEventDispatcher()
    calls: list[str] = []

    async def failing_handler(_: DomainEvent) -> None:
        raise ValueError("async handler failed")

    def trailing_handler(_: DomainEvent) -> None:
        calls.append("should-not-run")

    dispatcher.register(SampleDomainEvent, failing_handler)
    dispatcher.register(SampleDomainEvent, trailing_handler)

    with pytest.raises(ValueError, match="async handler failed"):
        await dispatcher.dispatch(SampleDomainEvent(message="hello"))

    assert calls == []
