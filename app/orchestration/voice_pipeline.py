# app/orchestration/voice_pipeline.py
from __future__ import annotations

from typing import Dict, Any, Callable

from app.orchestration.command_pipeline import CommandPipeline
from app.orchestration.action_pipeline import ActionPipeline


class VoicePipeline:
    """
    Handles voice input end-to-end.

    Steps:
    - Receive audio frames
    - Transcribe (external service)
    - Convert to command
    - Execute action
    """

    def __init__(
        self,
        transcriber: Callable[[bytes], str],
        command_pipeline: CommandPipeline,
        action_pipeline: ActionPipeline,
    ) -> None:
        self.transcriber = transcriber
        self.command_pipeline = command_pipeline
        self.action_pipeline = action_pipeline

    def process_audio(self, audio_bytes: bytes) -> Dict[str, Any]:
        text = self.transcriber(audio_bytes)
        command = self.command_pipeline.process(text)
        return self.action_pipeline.execute(command)
