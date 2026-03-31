# app/core/agents/goal_manager.py
from __future__ import annotations

from typing import List, Dict, Any


class GoalManager:
    """
    Tracks user goals across turns.

    This is intentionally simple; Section 7 will add deeper reasoning.
    """

    def __init__(self) -> None:
        self.goals: List[Dict[str, Any]] = []

    def add_goal(self, goal: str) -> None:
        self.goals.append({"goal": goal})

    def list_goals(self) -> List[Dict[str, Any]]:
        return list(self.goals)

    def clear(self) -> None:
        self.goals.clear()
