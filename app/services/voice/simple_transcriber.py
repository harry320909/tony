# app/services/voice/simple_transcriber.py
from __future__ import annotations

from .transcriber import Transcriber


class SimpleTranscriber(Transcriber):
    """
    Dummy STT engine for development.
    Replace with Whisper, Vosk, or external API later.
    """

    def transcribe(self, audio_bytes: bytes) -> str:
        return "[voice input detected but STT not implemented]"
