from dataclasses import dataclass, field


@dataclass
class LLMSettings:
    base_url: str = "http://localhost:11434"
    model: str = "llama3"


@dataclass
class AppSettings:
    llm: LLMSettings = field(default_factory=LLMSettings)
