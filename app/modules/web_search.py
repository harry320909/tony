# app/modules/web_search.py
from __future__ import annotations
import logging
import webbrowser
from urllib.parse import quote_plus


class WebSearch:
    """Classic web search tool (local-first orchestrator)."""

    def __init__(self) -> None:
        self.logger = logging.getLogger("Tony.WebSearch")

    def search(self, text: str) -> dict:
        query = quote_plus(text)
        url = f"https://www.google.com/search?q={query}"
        try:
            webbrowser.open(url)
            return {"success": True, "url": url}
        except Exception as exc:
            self.logger.error("WebSearch failed: %s", exc)
            return {"success": False, "error": str(exc)}
