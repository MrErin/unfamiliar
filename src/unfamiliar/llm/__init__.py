"""LLM integration — provider abstraction, briefing generation, mission generation.

This package provides:
- Provider factory for creating LangChain chat models
- Retry utilities for transient error handling
- Context builder for transforming analysis results
- Briefing generator for structured codebase summaries

Public API:
    from unfamiliar.llm import (
        create_chat_model,
        generate_briefing,
        BriefingResult,
        BriefingResponse,
        LLMError,
        ProviderError,
        AuthenticationError,
        BriefingGenerationError,
        TokenBudgetExceededError,
    )
"""

from unfamiliar.llm.briefing.generator import BriefingResult, generate_briefing
from unfamiliar.llm.briefing.schemas import BriefingResponse
from unfamiliar.llm.exceptions import (
    AuthenticationError,
    BriefingGenerationError,
    LLMError,
    ProviderError,
    TokenBudgetExceededError,
)
from unfamiliar.llm.providers import create_chat_model

__all__ = [
    # Factory
    "create_chat_model",
    # Briefing
    "generate_briefing",
    "BriefingResult",
    "BriefingResponse",
    # Exceptions
    "LLMError",
    "ProviderError",
    "AuthenticationError",
    "BriefingGenerationError",
    "TokenBudgetExceededError",
]
