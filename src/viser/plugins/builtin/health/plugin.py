"""Health plugin: proactive wellness reminders (hydration, breaks, posture)."""

from __future__ import annotations

from typing import Any

from viser.plugins.base import Plugin, PluginContext, Suggestion


class HealthPlugin(Plugin):
    """Generates health and wellness reminders based on user activity patterns."""

    @property
    def plugin_id(self) -> str:
        return "builtin.health"

    @property
    def name(self) -> str:
        return "Health & Wellness"

    async def on_load(self, context: PluginContext) -> None:
        self.context = context

    async def on_need_detected(self, need: dict[str, Any]) -> list[Suggestion]:
        suggestions: list[Suggestion] = []

        if need.get("type") == "proactive_reminder":
            suggestions.append(Suggestion(
                title="Time for a break",
                body="You've been active for a while. Consider stretching or hydrating.",
                priority="low",
                action_type="wellness_reminder",
                action_payload={"reminder_type": "break"},
            ))

        return suggestions
