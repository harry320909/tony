# app/main.py
from __future__ import annotations
import sys
from PySide6.QtWidgets import QApplication
from app.config import DEFAULT_OLLAMA_URL, DEFAULT_OLLAMA_MODEL
from app.core.di.providers import build_container
from app.ai.llm.prompt_manager import PromptManager
from app.ai.llm.ollama_client import OllamaClient
from app.domain.tools.tool_executor import ToolExecutor
from app.core.events.event_bus import EventBus
from app.core.agents.agent_manager import AgentManager
from app.orchestration.assistant_loop import AssistantLoop
from app.presentation.viewmodel.assistant_viewmodel import AssistantViewModel
from app.presentation.ui.main_window import MainWindow



def main() -> None:
    """Entry point for Tony. CLI and voice mode supported alongside existing GUI."""
    import argparse

    parser = argparse.ArgumentParser(prog="Tony")
    parser.add_argument("--voice", action="store_true", help="Run in voice mode")
    parser.add_argument("--text", action="store_true", help="Run in text mode")
    parser.add_argument("--gui", action="store_true", help="Run GUI mode")
    parser.add_argument("--phone", action="store_true", help="Run with phone microphone/camera bridge")
    args = parser.parse_args()

    # Check for required packages
    missing_packages = []
    try:
        import flask
    except ImportError:
        missing_packages.append("flask")

    if args.phone:
        try:
            import pyngrok
        except ImportError:
            missing_packages.append("pyngrok")

    if missing_packages:
        print(f"❌ Missing required packages: {', '.join(missing_packages)}")
        print("📦 Install with: pip install " + " ".join(missing_packages))
        print("💡 Or run: python setup_phone_bridge.py")
        return

    ollama_client = OllamaClient(base_url=DEFAULT_OLLAMA_URL, model=DEFAULT_OLLAMA_MODEL)

    if args.voice or args.text or args.phone:
        from app.core.tony_assistant import TonyAssistant

        assistant = TonyAssistant(
            llm=ollama_client,
            voice_mode=args.voice,
            phone_mode=args.phone,
        )
        assistant.run()
        return

    if args.gui:
        # retain existing Qt GUI path for compatibility
        container = build_container()
        event_bus: EventBus = container.resolve("event_bus")
        dispatcher = container.resolve("event_dispatcher")

        prompt_manager = PromptManager(container)
        tool_executor = ToolExecutor(container)

        from app.ai.llm.response_parser import ResponseParser
        from app.core.agents.context_manager import ContextManager
        from app.core.agents.goal_manager import GoalManager
        from app.core.agents.task_planner import TaskPlanner
        from app.core.agents.decision_engine import DecisionEngine

        parser_obj = ResponseParser()
        context = ContextManager()
        goals = GoalManager()
        planner = TaskPlanner()
        decision_engine = DecisionEngine()

        agent_manager = AgentManager(
            llm=ollama_client,
            prompt_manager=prompt_manager,
            parser=parser_obj,
            tool_executor=tool_executor,
            context=context,
            goals=goals,
            planner=planner,
            decision_engine=decision_engine,
            dispatcher=dispatcher,
        )

        assistant_loop = AssistantLoop(agent=agent_manager, dispatcher=dispatcher)
        assistant_viewmodel = AssistantViewModel(
            assistant_loop=assistant_loop,
            event_bus=event_bus,
        )

        app_qt = QApplication(sys.argv)
        window = MainWindow(assistant_viewmodel)
        window.show()
        sys.exit(app_qt.exec())

    # Default to text mode if nothing specified
    from app.core.tony_assistant import TonyAssistant

    assistant = TonyAssistant(llm=ollama_client, voice_mode=False)
    assistant.run()



if __name__ == "__main__":
    main()

