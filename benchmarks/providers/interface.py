from abc import ABC, abstractmethod
from typing import TypedDict, Optional


class ProviderResponse(TypedDict):
    text: str
    tokens: int
    latency_ms: int


class ProviderConfig(TypedDict):
    model_id: str
    max_tokens: int
    temperature: float
    api_key: Optional[str]
    api_base: Optional[str]


class ModelProvider(ABC):
    def __init__(self, model_config: dict):
        self.model_id = model_config["config"]["model_id"]
        self.max_tokens = model_config["config"].get("max_tokens", 4096)
        self.temperature = model_config["config"].get("temperature", 0.0)
        self.api_key = model_config["config"].get("api_key", "")
        self.api_base = model_config["config"].get("api_base", "")
        self.max_retries = model_config.get("execution", {}).get("max_retries", 2)
        self.timeout_s = model_config.get("execution", {}).get("timeout_per_task_s", 120)

    @abstractmethod
    def call(self, prompt: str, task_id: Optional[str] = None) -> ProviderResponse:
        raise NotImplementedError

    @abstractmethod
    def health_check(self) -> bool:
        raise NotImplementedError

    def _count_tokens(self, text: str) -> int:
        return len(text.split())
