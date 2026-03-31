# app/orchestration/assistant_loop.py
from __future__ import annotations

from typing import Optional, Dict, Any

from app.core.events.event_dispatcher import EventDispatcher
from app.core.agents.agent_manager import AgentManager


class AssistantLoop:
    """
    High-level loop that processes user input and produces responses.

    This is the heart of Tony's runtime.
    """

    def __init__(
        self,
        agent: AgentManager,
        dispatcher: EventDispatcher,
    ) -> None:
        self.agent = agent
        self.dispatcher = dispatcher
        self.turn_counter = 0

    def process_input(self, text: str) -> Dict[str, Any]:
        self.turn_counter += 1
        turn_id = f"turn_{self.turn_counter}"

        self.dispatcher.assistant_turn_started(turn_id, {"input": text})

        result = self.agent.handle_user_message(text)

        self.dispatcher.assistant_turn_completed(turn_id, {"result": result})

        return result
