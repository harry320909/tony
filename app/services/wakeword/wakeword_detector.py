# app/services/wakeword/wakeword_detector.py
from __future__ import annotations

from abc import ABC, abstractmethod


class WakewordDetector(ABC):
    """
    Abstract base class for wake-word detection engines.
    """

    @abstractmethod
    def detect(self, audio_bytes: bytes) -> bool:
        raise NotImplementedError
