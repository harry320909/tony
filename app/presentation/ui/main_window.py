# app/presentation/ui/main_window.py
from __future__ import annotations

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout
)
from PySide6.QtCore import Qt

from .chat_view import ChatView
from .input_bar import InputBar


class MainWindow(QMainWindow):
    """
    Main application window for Tony.
    """

    def __init__(self, viewmodel) -> None:
        super().__init__()

        self.viewmodel = viewmodel
        self.setWindowTitle("Tony Assistant")
        self.setMinimumSize(800, 600)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        self.chat_view = ChatView()
        self.input_bar = InputBar()

        layout.addWidget(self.chat_view, stretch=1)
        layout.addWidget(self.input_bar, stretch=0)

        self.setCentralWidget(central)

        # Connect UI → ViewModel
        self.input_bar.submitted.connect(self.viewmodel.on_user_input)

        # Connect ViewModel → UI
        self.viewmodel.message_added.connect(self.chat_view.add_message)
