from app.providers.base import LLMProvider
from app.providers.ollama import OllamaProvider

PROVIDERS = {OllamaProvider.name: OllamaProvider}


def get_provider(name: str) -> LLMProvider:
    if name not in PROVIDERS:
        valid = ", ".join(PROVIDERS)
        raise ValueError(f"Unknown LLM_PROVIDER '{name}'. Valid values: {valid}")
    return PROVIDERS[name]()
