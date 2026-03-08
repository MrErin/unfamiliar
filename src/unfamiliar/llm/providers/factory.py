"""Provider factory for creating LangChain chat models.

Provides a unified interface for creating chat models from different
LLM providers based on user configuration.
"""

from __future__ import annotations

import logging
import os
from typing import TYPE_CHECKING

from langchain.chat_models import init_chat_model

from unfamiliar.llm.exceptions import ProviderError

if TYPE_CHECKING:
    from langchain_core.language_models.chat_models import BaseChatModel

    from unfamiliar.config import UnfamiliarConfig

logger = logging.getLogger(__name__)

# Provider name to LangChain model provider identifier
_PROVIDER_MAP: dict[str, str] = {
    "anthropic": "anthropic",
    "glm": "zhipuai",
}

# Environment variable mapping for providers that use different names
# LangChain's ChatZhipuAI expects ZHIPUAI_API_KEY, but our config uses GLM_API_KEY
_ENV_VAR_OVERRIDES: dict[str, str] = {
    "glm": "ZHIPUAI_API_KEY",
}

# Default model for each provider
_DEFAULT_MODELS: dict[str, str] = {
    "anthropic": "claude-sonnet-4-5-20250929",
    "glm": "glm-4",
}

# Shared default parameters for all providers
_DEFAULT_TEMPERATURE = 0.2
_DEFAULT_MAX_TOKENS = 4096
_DEFAULT_MAX_RETRIES = 2


def create_chat_model(config: UnfamiliarConfig) -> BaseChatModel:
    """Create a LangChain chat model from user configuration.

    Args:
        config: User configuration containing provider selection and API keys.

    Returns:
        A configured BaseChatModel instance ready for use.

    Raises:
        ProviderError: If the provider is unknown, API key is missing,
            or the provider package is not installed.
    """
    provider = config.provider.lower().strip()
    logger.debug("Creating chat model for provider: %s", provider)

    if provider not in _PROVIDER_MAP:
        raise ProviderError(
            f"Unknown provider: '{config.provider}'. "
            f"Supported providers: {', '.join(sorted(_PROVIDER_MAP.keys()))}"
        )

    lc_provider = _PROVIDER_MAP[provider]
    model_name = _DEFAULT_MODELS[provider]

    # Handle environment variable mapping for providers with non-standard names
    # GLM uses GLM_API_KEY in our config, but ChatZhipuAI expects ZHIPUAI_API_KEY
    if provider in _ENV_VAR_OVERRIDES:
        target_env_var = _ENV_VAR_OVERRIDES[provider]
        if target_env_var not in os.environ:
            # Try to get API key from config and set the expected env var
            from unfamiliar.config import resolve_api_key

            try:
                api_key = resolve_api_key(provider, config)
                os.environ[target_env_var] = api_key
                logger.debug(
                    "Mapped %s API key to %s environment variable",
                    provider,
                    target_env_var,
                )
            except Exception as exc:
                raise ProviderError(
                    f"No API key found for provider '{provider}'. "
                    f"Set {target_env_var} environment variable or add to config."
                ) from exc
    else:
        # For standard providers, verify API key is available
        from unfamiliar.config import resolve_api_key

        try:
            resolve_api_key(provider, config)
        except Exception as exc:
            raise ProviderError(
                f"No API key found for provider '{provider}'. "
                f"Set the appropriate environment variable or add to config."
            ) from exc

    try:
        model = init_chat_model(
            model=model_name,
            model_provider=lc_provider,
            temperature=_DEFAULT_TEMPERATURE,
            max_tokens=_DEFAULT_MAX_TOKENS,
            max_retries=_DEFAULT_MAX_RETRIES,
        )
        logger.info(
            "Created %s chat model: %s (temperature=%.1f, max_tokens=%d)",
            provider,
            model_name,
            _DEFAULT_TEMPERATURE,
            _DEFAULT_MAX_TOKENS,
        )
        return model
    except ImportError as exc:
        raise ProviderError(
            f"Failed to initialize {provider} provider. "
            f"Ensure the required package is installed: {exc}"
        ) from exc
    except Exception as exc:
        raise ProviderError(
            f"Failed to initialize {provider} provider: {exc}"
        ) from exc
