# app/presentation/ui/input_bar.py
from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QPushButton
)
from PySide6.QtCore import Signal


class InputBar(QWidget):
    """
    Text input bar with submit button.
    """

    submitted = Signal(str)

    def __init__(self) -> None:
        super().__init__()

        layout = QHBoxLayout(self)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Type a message...")

        self.button = QPushButton("Send")

        layout.addWidget(self.input)
        layout.addWidget(self.button)

        self.button.clicked.connect(self._emit)
        self.input.returnPressed.connect(self._emit)

    def _emit(self) -> None:
        text = self.input.text().strip()
        if text:
            self.submitted.emit(text)
            self.input.clear()
