"""Provider 模块"""

from context_probe.providers.base import BaseProvider, StreamChunk, TestResult
from context_probe.providers.openai import OpenAIProvider
from context_probe.providers.anthropic import AnthropicProvider
from context_probe.providers.local import LocalProvider, OllamaProvider, VLLMProvider

__all__ = [
    "BaseProvider",
    "TestResult",
    "StreamChunk",
    "OpenAIProvider",
    "AnthropicProvider",
    "LocalProvider",
    "OllamaProvider",
    "VLLMProvider",
    "create_provider",
]


def create_provider(
    provider_type: str,
    name: str,
    base_url: str,
    model: str,
    api_key: str | None = None,
    **kwargs: object,
) -> BaseProvider:
    """创建 Provider 实例

    Args:
        provider_type: 提供商类型 (openai, openai_compatible, anthropic, ollama, vllm)
        name: 提供商名称
        base_url: API 基础 URL
        model: 模型名称
        api_key: API 密钥
        **kwargs: 其他参数

    Returns:
        Provider 实例
    """
    provider_type = provider_type.lower()

    if provider_type in ("openai", "openai_compatible"):
        return OpenAIProvider(name=name, base_url=base_url, model=model, api_key=api_key, **kwargs)
    elif provider_type == "anthropic":
        return AnthropicProvider(name=name, base_url=base_url or "https://api.anthropic.com", model=model, api_key=api_key, **kwargs)
    elif provider_type in ("ollama", "local"):
        return OllamaProvider(name=name, base_url=base_url or "http://localhost:11434", model=model, provider_type="ollama", **kwargs)
    elif provider_type == "vllm":
        return VLLMProvider(name=name, base_url=base_url, model=model, provider_type="vllm", **kwargs)
    else:
        raise ValueError(f"Unknown provider type: {provider_type}")
