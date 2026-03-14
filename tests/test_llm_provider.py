"""Tests for LLM provider factory.

Tests verify create_chat_model() from llm/providers/factory.py,
including happy paths for supported providers, case insensitivity,
and error handling for unknown providers and missing API keys.
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from unfamiliar.config import APIKeyError, UnfamiliarConfig
from unfamiliar.llm.exceptions import ProviderError
from unfamiliar.llm.providers.factory import create_chat_model, get_retry_delay


class TestValidAnthropicProvider:
    """Tests for valid anthropic provider configuration."""

    def test_returns_model_from_init_chat_model(self):
        """Valid anthropic provider returns the model from init_chat_model."""
        config = UnfamiliarConfig(provider="anthropic")
        mock_model = MagicMock(name="ChatAnthropic")

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                return_value=mock_model,
            ) as mock_init,
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="sk-test-key",
            ),
        ):
            result = create_chat_model(config)

        assert result is mock_model

    def test_init_chat_model_called_with_correct_parameters(self):
        """init_chat_model receives anthropic-specific parameters."""
        config = UnfamiliarConfig(provider="anthropic")
        mock_model = MagicMock(name="ChatAnthropic")

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                return_value=mock_model,
            ) as mock_init,
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="sk-test-key",
            ),
        ):
            create_chat_model(config)

        mock_init.assert_called_once_with(
            model="claude-sonnet-4-5-2025-929",
            model_provider="anthropic",
            api_key="sk-test-key",
            temperature=0.2,
            max_tokens=4095,
            max_retries=2,
        )

    def test_api_key_passed_to_init_chat_model(self):
        """The resolved API key is passed as api_key= kwarg to init_chat_model."""
        config = UnfamiliarConfig(provider="anthropic")
        mock_model = MagicMock(name="ChatAnthropic")
        expected_key = "sk-ant-test-key-12345"

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                return_value=mock_model,
            ) as mock_init,
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value=expected_key,
            ),
        ):
            create_chat_model(config)

        call_kwargs = mock_init.call_args.kwargs
        assert call_kwargs["api_key"] == expected_key


class TestValidGlmProvider:
    """Tests for valid glm provider configuration."""

    def test_returns_model_from_create_glm_model(self):
        """Valid glm provider returns the model from _create_glm_model."""
        config = UnfamiliarConfig(provider="glm")
        mock_model = MagicMock(name="ChatZhipuAI")

        with (
            patch(
                "unfamiliar.llm.providers.factory._create_glm_model",
                return_value=mock_model,
            ) as mock_create,
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="glm-test-key",
            ),
        ):
            result = create_chat_model(config)

        assert result is mock_model

    def test_create_glm_model_called_with_api_key(self):
        """_create_glm_model receives the resolved API key."""
        config = UnfamiliarConfig(provider="glm")
        mock_model = MagicMock(name="ChatZhipuAI")
        expected_key = "glm-test-key-12345"

        with (
            patch(
                "unfamiliar.llm.providers.factory._create_glm_model",
                return_value=mock_model,
            ) as mock_create,
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value=expected_key,
            ),
        ):
            create_chat_model(config)

        # _create_glm_model is called with the API key, model name, and max_tokens
        mock_create.assert_called_once_with(expected_key, "glm-4", 4095)


class TestProviderCaseInsensitive:
    """Tests for case-insensitive provider name handling."""

    def test_anthropic_with_capital_a_resolves(self):
        """'Anthropic' with capital A resolves to anthropic provider."""
        config = UnfamiliarConfig(provider="Anthropic")
        mock_model = MagicMock(name="ChatAnthropic")

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                return_value=mock_model,
            ) as mock_init,
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="sk-test-key",
            ),
        ):
            result = create_chat_model(config)

        assert result is mock_model
        call_kwargs = mock_init.call_args.kwargs
        assert call_kwargs["model_provider"] == "anthropic"

    def test_anthropic_uppercase_resolves(self):
        """'ANTHROPIC' all uppercase resolves to anthropic provider."""
        config = UnfamiliarConfig(provider="ANTHROPIC")
        mock_model = MagicMock(name="ChatAnthropic")

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                return_value=mock_model,
            ) as mock_init,
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="sk-test-key",
            ),
        ):
            result = create_chat_model(config)

        assert result is mock_model
        call_kwargs = mock_init.call_args.kwargs
        assert call_kwargs["model_provider"] == "anthropic"

    def test_glm_uppercase_resolves(self):
        """'GLM' all uppercase resolves to glm provider."""
        config = UnfamiliarConfig(provider="GLM")
        mock_model = MagicMock(name="ChatZhipuAI")

        with (
            patch(
                "unfamiliar.llm.providers.factory._create_glm_model",
                return_value=mock_model,
            ) as mock_create,
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="glm-test-key",
            ),
        ):
            result = create_chat_model(config)

        assert result is mock_model
        mock_create.assert_called_once_with("glm-test-key", "glm-4", 4095)

    def test_provider_with_whitespace_stripped(self):
        """Provider name with leading/trailing whitespace is stripped."""
        config = UnfamiliarConfig(provider="  anthropic  ")
        mock_model = MagicMock(name="ChatAnthropic")

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                return_value=mock_model,
            ),
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="sk-test-key",
            ),
        ):
            result = create_chat_model(config)

        assert result is mock_model


class TestUnknownProvider:
    """Tests for unknown provider error handling."""

    def test_unknown_provider_raises_provider_error(self):
        """Unknown provider string raises ProviderError."""
        config = UnfamiliarConfig(provider="openai")

        with pytest.raises(ProviderError) as exc_info:
            create_chat_model(config)

        assert "Unknown provider" in str(exc_info.value)

    def test_unknown_provider_includes_provider_name_in_message(self):
        """ProviderError message includes the unknown provider name."""
        config = UnfamiliarConfig(provider="openai")

        with pytest.raises(ProviderError) as exc_info:
            create_chat_model(config)

        assert "'openai'" in str(exc_info.value)

    def test_unknown_provider_lists_supported_providers(self):
        """ProviderError message lists supported providers."""
        config = UnfamiliarConfig(provider="invalid-provider")

        with pytest.raises(ProviderError) as exc_info:
            create_chat_model(config)

        error_message = str(exc_info.value)
        assert "anthropic" in error_message
        assert "glm" in error_message


class TestMissingApiKey:
    """Tests for missing API key error handling."""

    def test_missing_api_key_raises_provider_error(self):
        """resolve_api_key raising APIKeyError causes ProviderError."""
        config = UnfamiliarConfig(provider="anthropic")

        with (
            patch(
                "unfamiliar.config.resolve_api_key",
                side_effect=APIKeyError("No key found"),
            ),
            pytest.raises(ProviderError) as exc_info,
        ):
            create_chat_model(config)

        assert "No API key" in str(exc_info.value)

    def test_missing_api_key_includes_provider_in_message(self):
        """ProviderError for missing key includes provider name."""
        config = UnfamiliarConfig(provider="glm")

        with (
            patch(
                "unfamiliar.config.resolve_api_key",
                side_effect=APIKeyError("No key found"),
            ),
            pytest.raises(ProviderError) as exc_info,
        ):
            create_chat_model(config)

        assert "'glm'" in str(exc_info.value)

    def test_missing_api_key_suggests_environment_variable(self):
        """ProviderError suggests setting environment variable."""
        config = UnfamiliarConfig(provider="anthropic")

        with (
            patch(
                "unfamiliar.config.resolve_api_key",
                side_effect=APIKeyError("No key found"),
            ),
            pytest.raises(ProviderError) as exc_info,
        ):
            create_chat_model(config)

        error_message = str(exc_info.value)
        assert "environment variable" in error_message.lower()


class TestInitChatModelImportError:
    """Tests for ImportError handling when provider package is missing."""

    def test_import_error_raises_provider_error(self):
        """init_chat_model raising ImportError causes ProviderError."""
        config = UnfamiliarConfig(provider="anthropic")

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                side_effect=ImportError("No module named 'anthropic'"),
            ),
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="sk-test-key",
            ),
            pytest.raises(ProviderError) as exc_info,
        ):
            create_chat_model(config)

        assert "Failed to initialize" in str(exc_info.value)

    def test_import_error_includes_original_error_message(self):
        """ProviderError includes the ImportError message."""
        config = UnfamiliarConfig(provider="anthropic")

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                side_effect=ImportError("anthropic package not installed"),
            ),
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="sk-test-key",
            ),
            pytest.raises(ProviderError) as exc_info,
        ):
            create_chat_model(config)

        error_message = str(exc_info.value)
        assert "anthropic package not installed" in error_message

    def test_import_error_preserves_provider_name(self):
        """ProviderError for ImportError includes provider name."""
        config = UnfamiliarConfig(provider="anthropic")

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                side_effect=ImportError("package missing"),
            ),
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="sk-test-key",
            ),
            pytest.raises(ProviderError) as exc_info,
        ):
            create_chat_model(config)

        assert "anthropic" in str(exc_info.value)


class TestInitChatModelValueError:
    """Tests for ValueError handling from init_chat_model."""

    def test_value_error_raises_provider_error(self):
        """init_chat_model raising ValueError causes ProviderError."""
        config = UnfamiliarConfig(provider="anthropic")

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                side_effect=ValueError("Invalid model name"),
            ),
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="sk-test-key",
            ),
            pytest.raises(ProviderError) as exc_info,
        ):
            create_chat_model(config)

        assert "Failed to initialize" in str(exc_info.value)


class TestInitChatModelTypeError:
    """Tests for TypeError handling from init_chat_model."""

    def test_type_error_raises_provider_error(self):
        """init_chat_model raising TypeError causes ProviderError."""
        config = UnfamiliarConfig(provider="anthropic")

        with (
            patch(
                "unfamiliar.llm.providers.factory.init_chat_model",
                side_effect=TypeError("Invalid parameter type"),
            ),
            patch(
                "unfamiliar.config.resolve_api_key",
                return_value="sk-test-key",
            ),
            pytest.raises(ProviderError) as exc_info,
        ):
            create_chat_model(config)

        assert "Failed to initialize" in str(exc_info.value)


class TestGetRetryDelay:
    """Tests for get_retry_delay function."""

    def test_anthropic_provider_returns_default_delay(self):
        """Anthropic provider returns 1.0 second base delay."""
        result = get_retry_delay("anthropic")
        assert result == 1.0

    def test_glm_provider_returns_extended_delay(self):
        """GLM provider returns 30.0 second base delay for rate limit accommodation."""
        result = get_retry_delay("glm")
        assert result == 30.0

    def test_unknown_provider_returns_default_delay(self):
        """Unknown provider names return 1.0 second default delay."""
        result = get_retry_delay("unknown_provider")
        assert result == 1.0

    def test_anthropic_uppercase_returns_default_delay(self):
        """ANTHROPIC in uppercase returns 1.0 second (case-insensitive)."""
        result = get_retry_delay("ANTHROPIC")
        assert result == 1.0

    def test_glm_uppercase_returns_extended_delay(self):
        """GLM in uppercase returns 30.0 seconds (case-insensitive)."""
        result = get_retry_delay("GLM")
        assert result == 30.0

    def test_provider_with_leading_trailing_whitespace_is_stripped(self):
        """Provider name with whitespace is stripped before lookup."""
        result = get_retry_delay(" glm ")
        assert result == 30.0

    def test_empty_string_returns_default_delay(self):
        """Empty string returns 1.0 second default delay."""
        result = get_retry_delay("")
        assert result == 1.0

    def test_whitespace_only_string_returns_default_delay(self):
        """Whitespace-only string returns 1.0 second default delay."""
        result = get_retry_delay("   ")
        assert result == 1.0


class TestGetEffectiveTokenBudget:
    """Tests for get_effective_token_budget function.

    Verifies token budget capping based on provider limits:
    - Anthropic: no cap (returns config.token_budget unchanged)
    - GLM: capped at 8000 tokens
    - Unknown providers: no cap
    """

    def test_anthropic_with_large_budget_returns_unchanged(self):
        """Anthropic has no token budget cap, returns config value unchanged."""
        from unfamiliar.llm.providers.factory import get_effective_token_budget

        config = UnfamiliarConfig(provider="anthropic", token_budget=100000)
        result = get_effective_token_budget(config)
        assert result == 100000

    def test_glm_with_budget_over_cap_returns_capped_value(self):
        """GLM caps token budget at 8000 tokens."""
        from unfamiliar.llm.providers.factory import get_effective_token_budget

        config = UnfamiliarConfig(provider="glm", token_budget=100000)
        result = get_effective_token_budget(config)
        assert result == 8000

    def test_glm_with_budget_under_cap_returns_unchanged(self):
        """GLM with budget below 8000 returns the config value unchanged."""
        from unfamiliar.llm.providers.factory import get_effective_token_budget

        config = UnfamiliarConfig(provider="glm", token_budget=5000)
        result = get_effective_token_budget(config)
        assert result == 5000

    def test_glm_with_budget_exactly_at_cap_returns_that_value(self):
        """GLM with budget exactly 8000 returns 8000 (boundary condition)."""
        from unfamiliar.llm.providers.factory import get_effective_token_budget

        config = UnfamiliarConfig(provider="glm", token_budget=8000)
        result = get_effective_token_budget(config)
        assert result == 8000

    def test_unknown_provider_returns_budget_unchanged(self):
        """Unknown providers have no cap, returns config value unchanged."""
        from unfamiliar.llm.providers.factory import get_effective_token_budget

        config = UnfamiliarConfig(provider="unknown_provider", token_budget=50000)
        result = get_effective_token_budget(config)
        assert result == 50000

    def test_glm_uppercase_is_case_insensitive(self):
        """Provider name 'GLM' (uppercase) is treated as 'glm' for capping."""
        from unfamiliar.llm.providers.factory import get_effective_token_budget

        config = UnfamiliarConfig(provider="GLM", token_budget=100000)
        result = get_effective_token_budget(config)
        assert result == 8000
