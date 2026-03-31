# app/core/agents/agent_manager.py
from __future__ import annotations

from typing import Dict, Any, Optional

from app.ai.llm.ollama_client import OllamaClient
from app.ai.llm.prompt_manager import PromptManager
from app.ai.llm.response_parser import ResponseParser
from app.core.events.event_dispatcher import EventDispatcher
from app.domain.tools.tool_executor import ToolExecutor
from .context_manager import ContextManager
from .goal_manager import GoalManager
from .task_planner import TaskPlanner
from .decision_engine import DecisionEngine


class AgentManager:
    """
    High-level orchestrator for agent behavior.

    Responsibilities:
    - Build prompts
    - Query LLM
    - Parse responses
    - Decide whether to call tools or respond directly
    - Maintain context + goals
    """

    def __init__(
        self,
        llm: OllamaClient,
        prompt_manager: PromptManager,
        parser: ResponseParser,
        tool_executor: ToolExecutor,
        context: ContextManager,
        goals: GoalManager,
        planner: TaskPlanner,
        decision_engine: DecisionEngine,
        dispatcher: EventDispatcher,
    ) -> None:
        self.llm = llm
        self.prompt_manager = prompt_manager
        self.parser = parser
        self.tool_executor = tool_executor
        self.context = context
        self.goals = goals
        self.planner = planner
        self.decision_engine = decision_engine
        self.dispatcher = dispatcher

    def handle_user_message(self, message: str) -> Dict[str, Any]:
        # Update context
        self.context.add_user_message(message)

        # Build prompt
        prompt = self.prompt_manager.build_prompt(
            user_message=message,
            context=self.context.get_context(),
            tools=self.tool_executor.registry.list_tools(),
        )

        # Query LLM
        raw = self.llm.generate(prompt)
        parsed = self.parser.parse(raw)

        # Decide what to do
        decision = self.decision_engine.decide(parsed)

        if decision["action"] == "tool_call":
            tool = decision["tool"]
            result = self.tool_executor.execute(tool["name"], tool["args"])
            self.context.add_assistant_message(f"[Tool Result] {result}")
            return {"type": "tool_result", "result": result}

        # Normal assistant message
        self.context.add_assistant_message(parsed["content"])
        return {"type": "message", "content": parsed["content"]}
