"""Context Engine: the brain of Viser's proactive assistance pipeline.

Orchestrates: Signal → Pattern Recognition → Need Detection → Suggestion
"""

from __future__ import annotations

import logging
from uuid import UUID

from viser.events import Event, EventBusProtocol

from .signal_collector import SignalCollector
from .pattern_recognizer import PatternRecognizer
from .need_detector import NeedDetector
from .user_profiler import UserProfiler

logger = logging.getLogger(__name__)


class ContextEngine:
    """Orchestrates the signal-to-need detection pipeline."""

    def __init__(self, event_bus: EventBusProtocol) -> None:
        self.event_bus = event_bus
        self.signal_collector = SignalCollector()
        self.pattern_recognizer = PatternRecognizer()
        self.need_detector = NeedDetector()
        self.user_profiler = UserProfiler()

    async def start(self) -> None:
        """Subscribe to signal events and begin processing."""
        await self.event_bus.subscribe("signal.received", self._on_signal_received)
        logger.info("ContextEngine started")

    async def stop(self) -> None:
        await self.event_bus.unsubscribe("signal.received", self._on_signal_received)
        logger.info("ContextEngine stopped")

    async def _on_signal_received(self, event: Event) -> None:
        """Process incoming signal through the full pipeline."""
        user_id = UUID(event.payload["user_id"])

        # 1. Normalize signal
        signal = self.signal_collector.normalize(event.payload)

        # 2. Update user profile
        context = self.user_profiler.update(user_id, signal)

        # 3. Recognize patterns
        patterns = self.pattern_recognizer.match(user_id, context)

        # 4. Detect needs
        needs = self.need_detector.evaluate(user_id, context, patterns)

        # 5. Publish detected needs
        for need in needs:
            await self.event_bus.publish(Event(
                event_type="need.detected",
                payload={
                    "user_id": str(user_id),
                    "need_type": need["type"],
                    "confidence": need["confidence"],
                    "triggering_patterns": need.get("patterns", []),
                },
                source="context_engine",
            ))
