# app/services/notification/ui_detector.py
from __future__ import annotations

from typing import Dict, Any


class UIDetector:
    """
    Detects UI elements from screen data.
    """

    def detect(self, screen_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "not_implemented",
            "elements": []
        }
