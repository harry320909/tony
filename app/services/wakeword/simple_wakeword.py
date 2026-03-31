# app/services/wakeword/simple_wakeword.py
from __future__ import annotations

from .wakeword_detector import WakewordDetector


class SimpleWakewordDetector(WakewordDetector):
    """
    Dummy wake-word detector.
    Replace with TFLite KWS later.
    """

    def detect(self, audio_bytes: bytes) -> bool:
        return False
