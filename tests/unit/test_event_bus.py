"""Tests for the in-memory event bus."""

import asyncio
import pytest
from viser.events import Event, InMemoryEventBus


@pytest.fixture
def bus() -> InMemoryEventBus:
    return InMemoryEventBus()


@pytest.mark.asyncio
async def test_publish_subscribe(bus: InMemoryEventBus) -> None:
    received: list[Event] = []

    async def handler(event: Event) -> None:
        received.append(event)

    await bus.subscribe("test.event", handler)
    await bus.publish(Event(event_type="test.event", payload={"key": "value"}))

    assert len(received) == 1
    assert received[0].payload["key"] == "value"


@pytest.mark.asyncio
async def test_unsubscribe(bus: InMemoryEventBus) -> None:
    received: list[Event] = []

    async def handler(event: Event) -> None:
        received.append(event)

    await bus.subscribe("test.event", handler)
    await bus.unsubscribe("test.event", handler)
    await bus.publish(Event(event_type="test.event"))

    assert len(received) == 0


@pytest.mark.asyncio
async def test_multiple_handlers(bus: InMemoryEventBus) -> None:
    results: list[str] = []

    async def handler_a(event: Event) -> None:
        results.append("a")

    async def handler_b(event: Event) -> None:
        results.append("b")

    await bus.subscribe("test.event", handler_a)
    await bus.subscribe("test.event", handler_b)
    await bus.publish(Event(event_type="test.event"))

    assert sorted(results) == ["a", "b"]


@pytest.mark.asyncio
async def test_no_cross_event_delivery(bus: InMemoryEventBus) -> None:
    received: list[Event] = []

    async def handler(event: Event) -> None:
        received.append(event)

    await bus.subscribe("event.a", handler)
    await bus.publish(Event(event_type="event.b"))

    assert len(received) == 0
