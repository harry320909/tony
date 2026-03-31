
# app/ai/reasoning/chain_of_thought.py
from __future__ import annotations

from typing import Dict, Any, Optional

from app.ai.llm.ollama_client import OllamaClient
from app.ai.llm.prompt_manager import PromptManager
from app.ai.llm.response_parser import ResponseParser


class ChainOfThought:
    """
    Generates hidden reasoning + a clean final answer.

    The reasoning trace is NOT returned to the user.
    """

    def __init__(
        self,
        llm: OllamaClient,
        prompt_manager: PromptManager,
        parser: ResponseParser,
    ) -> None:
        self.llm = llm
        self.prompt_manager = prompt_manager
        self.parser = parser

    def reason(self, user_message: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        prompt = (
            "You are Tony. Think step-by-step internally, but ONLY output the final answer.\n"
            "User message: " + user_message + "\n"
            "Context: " + str(context or {}) + "\n"
            "Final answer:"
        )

        raw = self.llm.generate(prompt)
        parsed = self.parser.parse(raw)

        return {
            "final_answer": parsed.get("content", raw),
            "raw": raw,
        }
