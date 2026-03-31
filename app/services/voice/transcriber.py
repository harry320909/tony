# app/services/voice/transcriber.py
from __future__ import annotations

from abc import ABC, abstractmethod


class Transcriber(ABC):
    """
    Abstract base class for speech-to-text engines.
    """

    @abstractmethod
    def transcribe(self, audio_bytes: bytes) -> str:
        raise NotImplementedError
