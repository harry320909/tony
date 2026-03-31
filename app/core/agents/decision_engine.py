# app/core/agents/decision_engine.py
from __future__ import annotations

from typing import Dict, Any


class DecisionEngine:
    """
    Decides what the agent should do with the parsed LLM output.

    Output format:
    {
        "action": "message" | "tool_call",
        "tool": { ... } | None
    }
    """

    def decide(self, parsed: Dict[str, Any]) -> Dict[str, Any]:
        if parsed.get("type") == "tool_call":
            return {
                "action": "tool_call",
                "tool": parsed.get("tool"),
            }

        return {
            "action": "message",
            "tool": None,
        }
