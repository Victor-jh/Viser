"""Need detector: evaluates patterns and context to determine user needs."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from .pattern_recognizer import PatternMatch
from .user_profiler import UserContext


class NeedDetector:
    """Rule-based need detection with configurable thresholds."""

    def __init__(self, proactivity_level: str = "medium") -> None:
        self.proactivity_level = proactivity_level
        self._thresholds = {
            "low": 0.8,
            "medium": 0.6,
            "high": 0.4,
        }

    @property
    def threshold(self) -> float:
        return self._thresholds.get(self.proactivity_level, 0.6)

    def evaluate(
        self,
        user_id: UUID,
        context: UserContext,
        patterns: list[PatternMatch],
    ) -> list[dict[str, Any]]:
        """Evaluate patterns against rules and return detected needs."""
        needs: list[dict[str, Any]] = []

        for pattern in patterns:
            if pattern.confidence < self.threshold:
                continue

            if pattern.pattern_type == "time_habit":
                needs.append({
                    "type": "proactive_reminder",
                    "confidence": pattern.confidence,
                    "description": pattern.description,
                    "patterns": [pattern.pattern_type],
                })

            elif pattern.pattern_type == "recurring_type":
                needs.append({
                    "type": "task_suggestion",
                    "confidence": pattern.confidence,
                    "description": pattern.description,
                    "patterns": [pattern.pattern_type],
                })

        return needs
