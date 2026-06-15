from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

import pytest

from core.events.domain_event import DomainEvent
from infra.events.in_process_event_dispatcher import InProcessEventDispatcher


@dataclass(frozen=True, kw_only=True)
class SampleDomainEvent(DomainEvent):
    message: str


def test_domain_event_assigns_defaults() -> None:
    event = SampleDomainEvent(message="hello")

    assert isinstance(event.event_id, UUID)
    assert event.occurred_at.tzinfo == UTC
    assert event.message == "hello"


def test_domain_event_preserves_explicit_metadata() -> None:
    event_id = UUID("018f0000-0000-7000-8000-000000000001")
    occurred_at = datetime(2026, 1, 1, tzinfo=UTC)

    event = SampleDomainEvent(
        event_id=event_id,
        occurred_at=occurred_at,
        message="hello",
    )

    assert event.event_id == event_id
    assert event.occurred_at == occurred_at


@pytest.mark.asyncio
async def test_dispatcher_registers_and_dispatches_handler() -> None:
    dispatcher = InProcessEventDispatcher()
    received: list[DomainEvent] = []

    def handler(event: DomainEvent) -> None:
        received.append(event)

    dispatcher.register(SampleDomainEvent, handler)
    event = SampleDomainEvent(message="hello")

    await dispatcher.dispatch(event)

    assert received == [event]


@pytest.mark.asyncio
async def test_dispatcher_invokes_multiple_handlers_in_registration_order() -> None:
    dispatcher = InProcessEventDispatcher()
    calls: list[str] = []

    def first_handler(_: DomainEvent) -> None:
        calls.append("first")

    def second_handler(_: DomainEvent) -> None:
        calls.append("second")

    dispatcher.register(SampleDomainEvent, first_handler)
    dispatcher.register(SampleDomainEvent, second_handler)

    await dispatcher.dispatch(SampleDomainEvent(message="hello"))

    assert calls == ["first", "second"]


@pytest.mark.asyncio
async def test_dispatcher_awaits_async_handlers() -> None:
    dispatcher = InProcessEventDispatcher()
    calls: list[str] = []

    async def async_handler(_: DomainEvent) -> None:
        calls.append("async")

    dispatcher.register(SampleDomainEvent, async_handler)

    await dispatcher.dispatch(SampleDomainEvent(message="hello"))

    assert calls == ["async"]


@pytest.mark.asyncio
async def test_dispatcher_propagates_handler_exceptions() -> None:
    dispatcher = InProcessEventDispatcher()

    def failing_handler(_: DomainEvent) -> None:
        raise RuntimeError("handler failed")

    dispatcher.register(SampleDomainEvent, failing_handler)

    with pytest.raises(RuntimeError, match="handler failed"):
        await dispatcher.dispatch(SampleDomainEvent(message="hello"))


@pytest.mark.asyncio
async def test_dispatcher_ignores_unregistered_event_types() -> None:
    dispatcher = InProcessEventDispatcher()

    await dispatcher.dispatch(SampleDomainEvent(message="hello"))
