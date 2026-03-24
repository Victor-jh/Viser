"""Signal ingestion endpoint."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from viser.events import Event

router = APIRouter()


class SignalRequest(BaseModel):
    user_id: str
    source: str = "manual"
    signal_type: str = "activity"
    payload: dict[str, Any] = Field(default_factory=dict)


class SignalResponse(BaseModel):
    status: str = "received"
    timestamp: str


@router.post("/", response_model=SignalResponse)
async def ingest_signal(signal: SignalRequest, request: Request) -> SignalResponse:
    """Receive a signal and publish it to the event bus."""
    event_bus = request.app.state.event_bus
    now = datetime.now(timezone.utc)

    await event_bus.publish(Event(
        event_type="signal.received",
        payload={
            "user_id": signal.user_id,
            "source": signal.source,
            "signal_type": signal.signal_type,
            "payload": signal.payload,
            "timestamp": now.isoformat(),
        },
        source="api",
    ))

    return SignalResponse(timestamp=now.isoformat())
