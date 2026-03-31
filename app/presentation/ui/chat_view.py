# app/presentation/ui/chat_view.py
from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QScrollArea
)
from PySide6.QtCore import Qt


class ChatView(QWidget):
    """
    Scrollable chat history display.
    """

    def __init__(self) -> None:
        super().__init__()

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.container = QWidget()
        self.layout = QVBoxLayout(self.container)
        self.layout.setAlignment(Qt.AlignTop)

        self.scroll.setWidget(self.container)

        outer = QVBoxLayout(self)
        outer.addWidget(self.scroll)

    def add_message(self, role: str, text: str) -> None:
        label = QLabel(f"<b>{role}:</b> {text}")
        label.setWordWrap(True)
        self.layout.addWidget(label)
