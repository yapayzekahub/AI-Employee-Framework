from typing import Dict, Any
from llm_providers.base import LLMProvider
from llm_providers.openai import OpenAIProvider
from llm_providers.anthropic import AnthropicProvider
from llm_providers.ollama import OllamaProvider

__all__ = ["LLMProvider", "OpenAIProvider", "AnthropicProvider", "OllamaProvider", "get_provider"]

def get_provider(name: str, model: str = "default", **kwargs) -> LLMProvider:
    name_lower = name.lower()
    if name_lower in ("openai", "openai-compatible", "openrouter", "azure"):
        return OpenAIProvider(model=model, **kwargs)
    elif name_lower == "anthropic":
        return AnthropicProvider(model=model, **kwargs)
    elif name_lower == "ollama":
        return OllamaProvider(model=model, **kwargs)
    else:
        raise ValueError(f"Unsupported LLM provider: {name}. Use 'openai', 'anthropic', or 'ollama'.")
