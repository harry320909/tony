# app/modules/researcher.py
from __future__ import annotations
import logging

from app.ai.llm.ollama_client import OllamaClient


class Researcher:
    """Use the LLM to answer questions or summarize."""

    def __init__(self, llm: OllamaClient) -> None:
        self.llm = llm
        self.logger = logging.getLogger("Tony.Researcher")

    def answer(self, query: str) -> str:
        prompt = (
            f"You are Tony, a helpful, concise, bilingual assistant. "
            f"Answer the user query with step-by-step details in English and Spanish when useful.\n\nQuery: {query}\n"
        )
        text = self.llm.generate(prompt)
        return text.strip()
