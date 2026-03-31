# app/ai/reasoning/reflection_engine.py
from __future__ import annotations

from typing import Dict, Any

from app.ai.llm.ollama_client import OllamaClient


class ReflectionEngine:
    """
    Performs self-reflection on generated answers.

    Used for:
    - Error correction
    - Improving clarity
    - Ensuring alignment with goals
    """

    def __init__(self, llm: OllamaClient) -> None:
        self.llm = llm

    def reflect(self, answer: str) -> str:
        prompt = (
            "You are Tony. Review the following answer for clarity, correctness, and usefulness.\n"
            "If improvements are needed, rewrite it. If it's already good, return it unchanged.\n\n"
            f"Answer:\n{answer}\n\n"
            "Improved answer:"
        )

        improved = self.llm.generate(prompt)
        return improved.strip()
