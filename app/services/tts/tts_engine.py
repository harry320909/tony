# app/services/tts/tts_engine.py
from __future__ import annotations

from abc import ABC, abstractmethod


class TTSEngine(ABC):
    """
    Abstract base class for text-to-speech engines.
    """

    @abstractmethod
    def speak(self, text: str) -> None:
        raise NotImplementedError
