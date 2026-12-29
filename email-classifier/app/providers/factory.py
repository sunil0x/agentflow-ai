from app.providers.base import LLMProvider
from app.providers.gemini import GeminiProvider
from app.providers.groq import GroqProvider
from app.providers.ollama import OllamaProvider

PROVIDERS = {
    OllamaProvider.name: OllamaProvider,
    GeminiProvider.name: GeminiProvider,
    GroqProvider.name: GroqProvider,
}


def get_provider(name: str) -> LLMProvider:
    if name not in PROVIDERS:
        valid = ", ".join(PROVIDERS)
        raise ValueError(f"Unknown LLM_PROVIDER '{name}'. Valid values: {valid}")
    return PROVIDERS[name]()
