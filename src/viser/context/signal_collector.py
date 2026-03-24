"""Signal collector: normalizes raw signal data from various sources."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4


class NormalizedSignal:
    """A normalized signal ready for processing."""

    def __init__(
        self,
        signal_id: UUID,
        user_id: UUID,
        source: str,
        signal_type: str,
        payload: dict[str, Any],
        timestamp: datetime,
    ) -> None:
        self.signal_id = signal_id
        self.user_id = user_id
        self.source = source
        self.signal_type = signal_type
        self.payload = payload
        self.timestamp = timestamp


class SignalCollector:
    """Normalizes incoming signal payloads into a consistent format."""

    def normalize(self, raw: dict[str, Any]) -> NormalizedSignal:
        return NormalizedSignal(
            signal_id=UUID(raw.get("signal_id", str(uuid4()))),
            user_id=UUID(raw["user_id"]),
            source=raw.get("source", "unknown"),
            signal_type=raw.get("signal_type", "activity"),
            payload=raw.get("payload", {}),
            timestamp=datetime.fromisoformat(raw["timestamp"])
            if "timestamp" in raw
            else datetime.now(timezone.utc),
        )
