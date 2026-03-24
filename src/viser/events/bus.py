"""Event bus: async in-process pub/sub for inter-module communication."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from typing import Any, Protocol
from uuid import UUID, uuid4

from pydantic import BaseModel, Field
from datetime import datetime, timezone


class Event(BaseModel):
    """Base event transmitted through the bus."""

    event_id: UUID = Field(default_factory=uuid4)
    event_type: str
    payload: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source: str = ""


EventHandler = Any  # Callable[[Event], Awaitable[None]]


class EventBusProtocol(Protocol):
    async def publish(self, event: Event) -> None: ...
    async def subscribe(self, event_type: str, handler: EventHandler) -> None: ...
    async def unsubscribe(self, event_type: str, handler: EventHandler) -> None: ...


class InMemoryEventBus:
    """Async in-process event bus using asyncio tasks."""

    def __init__(self) -> None:
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)

    async def publish(self, event: Event) -> None:
        handlers = self._handlers.get(event.event_type, [])
        tasks = [asyncio.create_task(h(event)) for h in handlers]
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def subscribe(self, event_type: str, handler: EventHandler) -> None:
        self._handlers[event_type].append(handler)

    async def unsubscribe(self, event_type: str, handler: EventHandler) -> None:
        handlers = self._handlers.get(event_type, [])
        if handler in handlers:
            handlers.remove(handler)
