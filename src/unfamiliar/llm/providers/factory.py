"""Provider factory for creating LangChain chat models.

Provides a unified interface for creating chat models from different
LLM providers based on user configuration.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

from langchain.chat_models import init_chat_model

from unfamiliar.config import APIKeyError
from unfamiliar.llm.exceptions import ProviderError

if TYPE_CHECKING:
    from langchain_core.language_models.chat_models import BaseChatModel

    from unfamiliar.config import UnfamiliarConfig

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ProviderConfig:
    """Configuration for a single LLM provider.

    Attributes:
        langchain_id: Provider identifier LangChain uses internally
        default_model: Default model name to use if none specified
    """

    langchain_id: str
    default_model: str


# Provider configurations keyed by user-facing name
_PROVIDERS: dict[str, ProviderConfig] = {
    "anthropic": ProviderConfig("anthropic", "claude-sonnet-4-5-2025-929"),
    "glm": ProviderConfig("zhipuai", "glm-4"),  # GLM handled separately
}

# Shared default parameters for all providers
_DEFAULT_TEMPERATURE = 0.2
_DEFAULT_MAX_TOKENS = 4096
_DEFAULT_MAX_RETRIES = 2


def create_chat_model(config: UnfamiliarConfig) -> BaseChatModel:
    """Create a LangChain chat model from user configuration.

    Args:
        config: User configuration containing provider selection and API keys

    Returns:
        A configured BaseChatModel instance

    Raises:
        ProviderError: If the provider is unknown, API key is missing, or provider
        package is not installed.
    """
    provider = config.provider.lower().strip()
    logger.debug("Creating chat model for provider: %s", provider)

    # Validate provider exists
    if provider not in _PROVIDERS:
        raise ProviderError(
            f"Unknown provider: '{config.provider}'. "
            f"Supported providers: {', '.join(_PROVIDERS.keys())}"
        )

    # Resolve API key
    from unfamiliar.config import resolve_api_key

    try:
        api_key = resolve_api_key(provider, config)
    except APIKeyError as exc:
        raise ProviderError(
            f"No API key found for provider '{provider}'. "
            f"Set the appropriate environment variable or add it to the config."
        ) from exc

    # Create model - GLM needs special handling (not supported by init_chat_model)
    try:
        if provider == "glm":
            return _create_glm_model(api_key)
        else:
            return _create_standard_model(provider, _PROVIDERS[provider], api_key)
    except ImportError as exc:
        raise ProviderError(
            f"Failed to initialize {provider} provider. "
            f"Ensure the required package is installed: {exc}"
        ) from exc
    except (ValueError, TypeError) as exc:
        raise ProviderError(f"Failed to initialize {provider} provider: {exc}") from exc


def _create_standard_model(
    provider: str,
    provider_config: ProviderConfig,
    api_key: str,
) -> BaseChatModel:
    """Create a model using LangChain's init_chat_model (for supported providers)."""
    model = init_chat_model(
        model=provider_config.default_model,
        model_provider=provider_config.langchain_id,
        api_key=api_key,
        temperature=_DEFAULT_TEMPERATURE,
        max_tokens=_DEFAULT_MAX_TOKENS,
        max_retries=_DEFAULT_MAX_RETRIES,
    )
    logger.info(
        "Created %s chat model: %s (temperature=%.1f, max_tokens=%d)",
        provider,
        provider_config.default_model,
        _DEFAULT_TEMPERATURE,
        _DEFAULT_MAX_TOKENS,
    )
    return model


def _create_glm_model(api_key: str) -> BaseChatModel:
    """Create a GLM/Zhipu model using langchain-community's ChatZhipuAI."""
    from langchain_community.chat_models import ChatZhipuAI

    # glm-4-flash is more widely available and works better with free tier
    model = ChatZhipuAI(
        model="glm-4-flash",
        zhipuai_api_key=api_key,
        temperature=_DEFAULT_TEMPERATURE,
        # Don't set max_tokens - let the API use its defaults
        # Some GLM models don't accept this parameter
    )
    logger.info(
        "Created glm chat model: glm-4-flash (temperature=%.1f)",
        _DEFAULT_TEMPERATURE,
    )
    return model
