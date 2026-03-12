"""Per-category mission generator.

Generates investigation missions for a single category via one LLM call
with retry handling for transient errors.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from unfamiliar.constants import DEFAULT_TOKEN_BUDGET, InvestigationCategory
from unfamiliar.llm.exceptions import AuthenticationError, MissionGenerationError
from unfamiliar.llm.missions.context import (
    build_mission_context,
    build_module_descriptions,
)
from unfamiliar.llm.missions.prompts import MISSION_PROMPT
from unfamiliar.llm.missions.schemas import CategoryMissionsResponse
from unfamiliar.llm.retry import with_llm_retry

if TYPE_CHECKING:
    from langchain_core.language_models.chat_models import BaseChatModel

    from unfamiliar.analysis.models import AnalysisResult
    from unfamiliar.llm.briefing.generator import BriefingResult

logger = logging.getLogger(__name__)


def generate_category_missions(
    analysis: AnalysisResult,
    briefing_result: BriefingResult,
    category: InvestigationCategory,
    model: BaseChatModel,
    previous_missions: list[str] | None = None,
    token_budget: int = DEFAULT_TOKEN_BUDGET,
) -> CategoryMissionsResponse:
    """Generate missions for a single investigation category via one LLM call.

    Args:
        analysis: Complete AnalysisResult from analyze_repository().
        briefing_result: Complete BriefingResult from generate_briefing().
        category: The investigation category to generate missions for.
        model: A configured BaseChatModel instance.
        previous_missions: title_plain values from previously completed categories.
        token_budget: Total token budget (will be divided by 7 per category).

    Returns:
        CategoryMissionsResponse containing missions and chains for the category.

    Raises:
        AuthenticationError: If the LLM API returns a 401/403 error.
        MissionGenerationError: If generation fails after max retries.
    """
    if previous_missions is None:
        previous_missions = []

    logger.info("Generating missions for category: %s", category.value)

    # Build context for this category
    context = build_mission_context(
        analysis=analysis,
        briefing_result=briefing_result,
        category=category,
        previous_missions=previous_missions,
        token_budget=token_budget,
    )
    logger.debug(
        "Built mission context with %d characters for %s",
        len(context),
        category.value,
    )

    # Build module descriptions for linking
    module_descriptions = build_module_descriptions(briefing_result)

    # Get briefing summary
    briefing_summary = briefing_result.briefing.summary

    # Create the structured output chain (provider-agnostic)
    from unfamiliar.llm.structured import create_structured_chain

    chain = create_structured_chain(model, MISSION_PROMPT, CategoryMissionsResponse)

    # Prepare input
    input_data = {
        "category": category.value.replace("_", " ").title(),
        "briefing_summary": briefing_summary,
        "category_context": context,
        "module_descriptions": module_descriptions,
        "previous_missions": (
            "\n".join(f"- {title}" for title in previous_missions)
            if previous_missions
            else "None (this is the first category)"
        ),
    }

    # Call LLM with retry handling
    attempts = 0
    try:

        def invoke_chain() -> CategoryMissionsResponse:
            nonlocal attempts
            attempts += 1
            result = chain.invoke(input_data)
            if not isinstance(result, CategoryMissionsResponse):
                raise TypeError(
                    f"Expected CategoryMissionsResponse, got {type(result).__name__}"
                )
            return result

        response = with_llm_retry(invoke_chain, max_attempts=5)
    except AuthenticationError as exc:
        logger.error(
            "Mission generation failed for %s after %d attempts: %s",
            category.value,
            attempts,
            exc,
        )
        raise
    except Exception as exc:
        raise MissionGenerationError(
            f"Failed to generate missions: {exc}",
            category=category.value,
            attempts=attempts,
        ) from exc

    # Validate at least one mission was generated
    if not response.missions:
        logger.warning("LLM returned zero missions for %s", category.value)
        raise MissionGenerationError(
            "LLM returned no missions for this category",
            category=category.value,
            attempts=attempts,
        )

    logger.info(
        "Generated %d missions and %d chains for %s",
        len(response.missions),
        len(response.chains),
        category.value,
    )

    return response
