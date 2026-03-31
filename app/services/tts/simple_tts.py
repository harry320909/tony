# app/services/tts/simple_tts.py
from __future__ import annotations

from .tts_engine import TTSEngine


class SimpleTTS(TTSEngine):
    """
    Development TTS engine.
    Replace with Piper, Coqui, or system TTS later.
    """

    def speak(self, text: str) -> None:
        print(f"[TTS] {text}")
