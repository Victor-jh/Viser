"""Tasks plugin: proactive task management suggestions."""

from __future__ import annotations

from typing import Any

from viser.plugins.base import Plugin, PluginContext, Suggestion


class TasksPlugin(Plugin):
    """Suggests task-related actions based on user behavior patterns."""

    @property
    def plugin_id(self) -> str:
        return "builtin.tasks"

    @property
    def name(self) -> str:
        return "Task Management"

    async def on_load(self, context: PluginContext) -> None:
        self.context = context

    async def on_need_detected(self, need: dict[str, Any]) -> list[Suggestion]:
        suggestions: list[Suggestion] = []

        if need.get("type") == "task_suggestion":
            suggestions.append(Suggestion(
                title="Review your recurring tasks",
                body=f"Based on your pattern: {need.get('description', '')}",
                priority="medium",
                action_type="task_review",
                action_payload={"trigger": need.get("patterns", [])},
            ))

        return suggestions
