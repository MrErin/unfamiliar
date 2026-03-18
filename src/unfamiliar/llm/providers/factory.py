"""Provider factory for creating LangChain chat models.

Provides a unified interface for creating chat models from different
LLM providers based on user configuration.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from typing import TYPE_CHECKING

from langchain.chat_models import init_chat_model
from langchain_community.chat_models import ChatZhipuAI

from unfamiliar.config import APIKeyError, resolve_api_key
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
        max_token_budget: Maximum context token budget the provider can handle.
            Free-tier providers have strict TPM limits that require smaller contexts.
        retry_base_delay: Base delay in seconds for exponential backoff on retries.
            Providers with aggressive rate limits (GLM) need longer delays.
    """

    langchain_id: str
    default_model: str
    max_token_budget: int | None = None
    retry_base_delay: float = 1.0


# Provider configurations keyed by user-facing name
_PROVIDERS: dict[str, ProviderConfig] = {
    "anthropic": ProviderConfig("anthropic", "claude-sonnet-4-5-2025-929"),
    "glm": ProviderConfig(
        "zhipuai", "glm-4-flash", retry_base_delay=2.0
    ),  # GLM uses concurrency-based limits; sequential calls need short backoff only
}

# Shared default parameters for all providers
_DEFAULT_TEMPERATURE = 0.2
_DEFAULT_MAX_RETRIES = 2


def get_retry_delay(provider_name: str) -> float:
    """Return the appropriate base delay for retry backoff based on provider.

    Args:
        provider_name: Provider name (e.g., "anthropic", "glm"). Case-insensitive.

    Returns:
        Base delay in seconds for exponential backoff.
        Returns 1.0 for unknown providers.
    """
    provider = provider_name.lower().strip()
    config = _PROVIDERS.get(provider)
    if config:
        return config.retry_base_delay
    return 1.0  # Default for unknown providers


def _get_default_max_tokens(model_name: str | None = None) -> int:
    """Get max_tokens from environment, model family, or fallback default.

    Priority: UNFAMILIAR_MAX_TOKENS env var > model-family default > 4095.

    GLM Flash models are capped at 4095 (documented hardware limit).
    GLM standard models (GLM-4, GLM-4.5, GLM-4.7, GLM-5+) support up to 128K
    output tokens; we default to 4096 for those.
    """
    env_value = os.environ.get("UNFAMILIAR_MAX_TOKENS")
    if env_value:
        try:
            return int(env_value)
        except ValueError:
            logger.warning(
                "Invalid UNFAMILIAR_MAX_TOKENS value '%s', using default",
                env_value,
            )

    if model_name:
        return _max_tokens_for_glm_model(model_name)

    return 4095


def _max_tokens_for_glm_model(model_name: str) -> int:
    """Return the default max_tokens for a GLM model based on its family.

    Flash models have a documented 4095 ceiling.
    Standard/premium models (GLM-4, GLM-4.5, GLM-4.7, GLM-5+) support 128K
    but 4096 is a practical default for structured generation.
    """
    if "flash" in model_name.lower():
        return 4095
    return 4096


def get_effective_token_budget(config: UnfamiliarConfig) -> int:
    """Return the token budget capped by provider limits.

    If the provider defines a max_token_budget and the user's configured
    budget exceeds it, returns the provider cap instead.
    """
    provider = config.provider.lower().strip()
    provider_config = _PROVIDERS.get(provider)
    if provider_config and provider_config.max_token_budget is not None:
        return min(config.token_budget, provider_config.max_token_budget)
    return config.token_budget


def create_chat_model(
    config: UnfamiliarConfig,
    max_tokens: int | None = None,
) -> BaseChatModel:
    """Create a LangChain chat model from user configuration.

    Args:
        config: User configuration containing provider selection and API keys
        max_tokens: Override max output tokens. If None, uses UNFAMILIAR_MAX_TOKENS
            env var, then model-family default (Flash→4095, others→4096).

    Returns:
        A configured BaseChatModel instance

    Raises:
        ProviderError: If the provider is unknown, API key is missing, or provider
        package is not installed.
    """
    provider = config.provider.lower().strip()
    model_override = os.environ.get("UNFAMILIAR_MODEL")
    logger.debug("Creating chat model for provider: %s", provider)

    # Validate provider exists
    if provider not in _PROVIDERS:
        raise ProviderError(
            f"Unknown provider: '{config.provider}'. "
            f"Supported providers: {', '.join(_PROVIDERS.keys())}"
        )

    try:
        api_key = resolve_api_key(provider, config)
    except APIKeyError as exc:
        raise ProviderError(
            f"No API key found for provider '{provider}'. "
            f"Set the appropriate environment variable or add it to the config."
        ) from exc

    # Create model - GLM needs special handling (not supported by init_chat_model)
    try:
        model_name = model_override or _PROVIDERS[provider].default_model
        # GLM model families have different max_tokens ceilings
        glm_model_hint = model_name if provider == "glm" else None
        effective_max_tokens = max_tokens or _get_default_max_tokens(glm_model_hint)
        if provider == "glm":
            return _create_glm_model(api_key, model_name, effective_max_tokens)
        else:
            return _create_standard_model(
                provider,
                _PROVIDERS[provider],
                api_key,
                model_name,
                effective_max_tokens,
            )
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
    model_name: str | None = None,
    max_tokens: int = 4095,
) -> BaseChatModel:
    """Create a model using LangChain's init_chat_model (for supported providers)."""
    resolved_model = model_name or provider_config.default_model
    model = init_chat_model(
        model=resolved_model,
        model_provider=provider_config.langchain_id,
        api_key=api_key,
        temperature=_DEFAULT_TEMPERATURE,
        max_tokens=max_tokens,
        max_retries=_DEFAULT_MAX_RETRIES,
    )
    logger.info(
        "Created %s chat model: %s (temperature=%.1f, max_tokens=%d)",
        provider,
        resolved_model,
        _DEFAULT_TEMPERATURE,
        max_tokens,
    )
    return model


def _create_glm_model(
    api_key: str,
    model_name: str,
    max_tokens: int = 4095,
) -> BaseChatModel:

    model = ChatZhipuAI(
        model=model_name,
        zhipuai_api_key=api_key,
        temperature=_DEFAULT_TEMPERATURE,
        max_tokens=max_tokens,
    )
    logger.info(
        "Created glm chat model: %s (temperature=%.1f, max_tokens=%d)",
        model_name,
        _DEFAULT_TEMPERATURE,
        max_tokens,
    )
    return model
