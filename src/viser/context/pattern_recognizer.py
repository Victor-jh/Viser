"""Pattern recognizer: identifies recurring behavioral patterns from signals."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from uuid import UUID

from .user_profiler import UserContext


@dataclass
class PatternMatch:
    """A detected pattern with confidence score."""

    pattern_type: str
    description: str
    confidence: float  # 0.0 - 1.0
    evidence_count: int


class PatternRecognizer:
    """Detects recurring patterns in user signal history."""

    def __init__(self, min_occurrences: int = 3, confidence_threshold: float = 0.5) -> None:
        self.min_occurrences = min_occurrences
        self.confidence_threshold = confidence_threshold

    def match(self, user_id: UUID, context: UserContext) -> list[PatternMatch]:
        patterns: list[PatternMatch] = []

        # Detect recurring signal type sequences
        patterns.extend(self._detect_type_frequency(context))

        # Detect time-of-day habits
        patterns.extend(self._detect_time_habits(context))

        return [p for p in patterns if p.confidence >= self.confidence_threshold]

    def _detect_type_frequency(self, context: UserContext) -> list[PatternMatch]:
        """Find signal types that occur frequently."""
        type_counts = Counter(s.signal_type for s in context.recent_signals)
        results = []
        for signal_type, count in type_counts.items():
            if count >= self.min_occurrences:
                confidence = min(count / (self.min_occurrences * 3), 1.0)
                results.append(PatternMatch(
                    pattern_type="recurring_type",
                    description=f"User frequently performs '{signal_type}' actions",
                    confidence=confidence,
                    evidence_count=count,
                ))
        return results

    def _detect_time_habits(self, context: UserContext) -> list[PatternMatch]:
        """Find actions that cluster at specific times of day."""
        hour_counts: Counter[int] = Counter()
        for signal in context.recent_signals:
            hour_counts[signal.timestamp.hour] += 1

        results = []
        for hour, count in hour_counts.items():
            if count >= self.min_occurrences:
                confidence = min(count / (self.min_occurrences * 2), 1.0)
                results.append(PatternMatch(
                    pattern_type="time_habit",
                    description=f"User is active around {hour}:00",
                    confidence=confidence,
                    evidence_count=count,
                ))
        return results
