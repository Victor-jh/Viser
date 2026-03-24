"""User profiler: maintains live per-user context state."""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID

from .signal_collector import NormalizedSignal

MAX_SIGNAL_HISTORY = 100


@dataclass
class UserContext:
    """Live context state for a single user."""

    user_id: UUID
    recent_signals: deque[NormalizedSignal] = field(
        default_factory=lambda: deque(maxlen=MAX_SIGNAL_HISTORY)
    )
    session_start: datetime | None = None
    last_interaction: datetime | None = None

    @property
    def signal_count(self) -> int:
        return len(self.recent_signals)


class UserProfiler:
    """Maintains and updates per-user context from incoming signals."""

    def __init__(self) -> None:
        self._contexts: dict[UUID, UserContext] = defaultdict(
            lambda: UserContext(user_id=UUID(int=0))
        )

    def update(self, user_id: UUID, signal: NormalizedSignal) -> UserContext:
        if user_id not in self._contexts:
            self._contexts[user_id] = UserContext(
                user_id=user_id,
                session_start=datetime.now(timezone.utc),
            )

        ctx = self._contexts[user_id]
        ctx.recent_signals.append(signal)
        ctx.last_interaction = datetime.now(timezone.utc)
        return ctx

    def get(self, user_id: UUID) -> UserContext | None:
        return self._contexts.get(user_id)
