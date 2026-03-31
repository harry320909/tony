# app/services/notification/context_extractor.py
from __future__ import annotations

from typing import Dict, Any


class ContextExtractor:
    """
    Extracts semantic context from UI elements.
    """

    def extract(self, ui_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "not_implemented",
            "context": {}
        }
