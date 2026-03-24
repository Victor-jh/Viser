"""Tests for the pattern recognizer."""

from datetime import datetime, timezone
from uuid import uuid4

from viser.context.pattern_recognizer import PatternRecognizer
from viser.context.signal_collector import NormalizedSignal
from viser.context.user_profiler import UserContext


def _make_signal(signal_type: str = "activity", hour: int = 9) -> NormalizedSignal:
    return NormalizedSignal(
        signal_id=uuid4(),
        user_id=uuid4(),
        source="test",
        signal_type=signal_type,
        payload={},
        timestamp=datetime(2026, 3, 24, hour, 0, 0, tzinfo=timezone.utc),
    )


def test_detects_recurring_type() -> None:
    recognizer = PatternRecognizer(min_occurrences=3)
    user_id = uuid4()
    ctx = UserContext(user_id=user_id)
    for _ in range(5):
        ctx.recent_signals.append(_make_signal("task_check"))

    patterns = recognizer.match(user_id, ctx)
    type_patterns = [p for p in patterns if p.pattern_type == "recurring_type"]
    assert len(type_patterns) >= 1
    assert type_patterns[0].evidence_count == 5


def test_detects_time_habit() -> None:
    recognizer = PatternRecognizer(min_occurrences=3)
    user_id = uuid4()
    ctx = UserContext(user_id=user_id)
    for _ in range(4):
        ctx.recent_signals.append(_make_signal(hour=9))

    patterns = recognizer.match(user_id, ctx)
    time_patterns = [p for p in patterns if p.pattern_type == "time_habit"]
    assert len(time_patterns) >= 1
    assert "9:00" in time_patterns[0].description


def test_below_threshold_not_detected() -> None:
    recognizer = PatternRecognizer(min_occurrences=5)
    user_id = uuid4()
    ctx = UserContext(user_id=user_id)
    for _ in range(2):
        ctx.recent_signals.append(_make_signal())

    patterns = recognizer.match(user_id, ctx)
    assert len(patterns) == 0
