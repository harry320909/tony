# app/core/agents/task_planner.py
from __future__ import annotations

from typing import Dict, Any, List


class TaskPlanner:
    """
    Converts user intent into actionable tasks.

    This is a lightweight planner; deeper reasoning happens in Section 7.
    """

    def plan(self, parsed: Dict[str, Any]) -> List[Dict[str, Any]]:
        if parsed.get("type") == "tool_call":
            return [{"type": "tool", "tool": parsed["tool"]}]
        return [{"type": "message", "content": parsed.get("content", "")}]
