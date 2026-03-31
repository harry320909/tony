# app/ai/reasoning/plan_executor.py
from __future__ import annotations

from typing import List, Dict, Any

from app.domain.tools.tool_executor import ToolExecutor
from app.ai.reasoning.chain_of_thought import ChainOfThought
from app.ai.reasoning.reflection_engine import ReflectionEngine


class PlanExecutor:
    """
    Executes multi-step plans.

    Each step is a dict:
    {
        "type": "tool" | "reason" | "message",
        "tool": { "name": ..., "args": ... },
        "content": "..."
    }
    """

    def __init__(
        self,
        tool_executor: ToolExecutor,
        cot: ChainOfThought,
        reflection: ReflectionEngine,
    ) -> None:
        self.tool_executor = tool_executor
        self.cot = cot
        self.reflection = reflection

    def execute(self, steps: List[Dict[str, Any]]) -> Dict[str, Any]:
        results = []

        for step in steps:
            step_type = step.get("type")

            if step_type == "tool":
                tool = step["tool"]
                result = self.tool_executor.execute(tool["name"], tool["args"])
                results.append({"tool_result": result})

            elif step_type == "reason":
                reasoning = self.cot.reason(step["content"])
                improved = self.reflection.reflect(reasoning["final_answer"])
                results.append({"reasoning": improved})

            elif step_type == "message":
                results.append({"message": step["content"]})

        return {"results": results}
