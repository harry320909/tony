# app/ai/llm/ollama_client.py
from __future__ import annotations

import json
import logging
import requests
from typing import Dict, Any, List, Optional

from app.core.events.event_dispatcher import EventDispatcher


class OllamaClient:
    """
    Client for interacting with the Ollama local LLM server.
    Supports streaming NDJSON responses (Ollama 0.19+).
    """

    def __init__(
        self,
        base_url: str,
        model: str,
        dispatcher: Optional[EventDispatcher] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.dispatcher = dispatcher
        self.logger = logging.getLogger("Tony.OllamaClient")

    # ---------------------------------------------------------
    # Internal POST helper that handles NDJSON streaming
    # ---------------------------------------------------------
    def _post(self, path: str, payload: Dict[str, Any]) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/{path}"

        if self.dispatcher:
            self.dispatcher.llm_request_started({"url": url, "payload": payload})

        response = requests.post(url, json=payload, stream=True)

        chunks: List[Dict[str, Any]] = []

        for line in response.iter_lines():
            if not line:
                continue

            try:
                obj = json.loads(line.decode("utf-8"))
                chunks.append(obj)

                if self.dispatcher:
                    self.dispatcher.llm_chunk_received(obj)

            except Exception:
                continue

        if self.dispatcher:
            self.dispatcher.llm_request_completed({"chunks": chunks})

        return chunks

    # ---------------------------------------------------------
    # Public method: generate text from the model
    # ---------------------------------------------------------
    def generate(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False  # Use non-streaming for reliability
        }

        try:
            # Use direct requests call for non-streaming
            import requests
            url = f"{self.base_url}/api/generate"
            response = requests.post(url, json=payload, timeout=60)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "").strip()
        except requests.exceptions.Timeout as e:
            self.logger.warning(f"Ollama request timed out: {e}")
            return "Sorry, the language model timed out. Please try again."
        except Exception as e:
            self.logger.error(f"Ollama generate failed: {e}", exc_info=True)
            return "Sorry, I could not reach the language model. Please try again later."
