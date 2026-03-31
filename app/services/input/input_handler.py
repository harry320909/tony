# app/services/input/input_handler.py
from __future__ import annotations

from typing import Callable


class InputHandler:
    """
    Handles text input from any source (CLI, GUI, network).
    """

    def __init__(self, callback: Callable[[str], None]) -> None:
        self.callback = callback

    def receive(self, text: str) -> None:
        self.callback(text)
