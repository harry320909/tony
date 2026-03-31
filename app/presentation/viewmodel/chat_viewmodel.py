# app/presentation/viewmodel/chat_viewmodel.py
from __future__ import annotations

from PySide6.QtCore import QObject, Signal, QThread, Slot

from app.orchestration.command_pipeline import CommandPipeline
from app.orchestration.action_pipeline import ActionPipeline


class Worker(QObject):
    finished = Signal(dict)

    def __init__(self, action_pipeline: ActionPipeline, command: dict):
        super().__init__()
        self.action_pipeline = action_pipeline
        self.command = command

    @Slot()
    def run(self):
        result = self.action_pipeline.execute(self.command)
        self.finished.emit(result)


class ChatViewModel(QObject):
    message_added = Signal(str, str)  # role, text

    def __init__(
        self,
        command_pipeline: CommandPipeline,
        action_pipeline: ActionPipeline,
    ) -> None:
        super().__init__()

        self.command_pipeline = command_pipeline
        self.action_pipeline = action_pipeline

    def on_user_input(self, text: str) -> None:
        # Show user message immediately
        self.message_added.emit("User", text)

        # Convert to command
        command = self.command_pipeline.process(text)

        # Create worker thread
        self.thread = QThread()
        self.worker = Worker(self.action_pipeline, command)
        self.worker.moveToThread(self.thread)

        # Connect signals
        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self._handle_result)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        # Start background work
        self.thread.start()

    @Slot(dict)
    def _handle_result(self, result: dict) -> None:
        if result.get("type") == "message":
            self.message_added.emit("Tony", result["content"])
        elif result.get("type") == "tool_result":
            self.message_added.emit("Tony", str(result["result"]))
        else:
            self.message_added.emit("Tony", str(result))
