#!/usr/bin/env python3
"""Tests the unfamiliar pipeline against a local project.

Writes detailed output (including prompts sent to LLM) to _planning/output.md.
Console gets a condensed progress view.

Usage:
    # Analysis only (no LLM calls, no API key needed)
    python _planning/testing_script.py

    # With Anthropic (default provider)
    ANTHROPIC_API_KEY=sk-ant-... python _planning/testing_script.py

    # With GLM/Zhipu
    GLM_API_KEY=your-key UNFAMILIAR_PROVIDER=glm python _planning/testing_script.py

Environment variables:
    ANTHROPIC_API_KEY    # API key for Anthropic
    GLM_API_KEY          # API key for GLM/Zhipu
    UNFAMILIAR_API_KEY   # Generic fallback (works with any provider)
    UNFAMILIAR_PROVIDER  # Override provider: "anthropic" or "glm"
    UNFAMILIAR_MODEL     # Override model name (e.g., "glm-4.7-Flash")
    UNFAMILIAR_MAX_TOKENS  # Override max output tokens (default: 4095, try 8192 for
    larger responses)
"""

from __future__ import annotations

import os
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from unfamiliar.analysis.orchestrator import analyze_repository
from unfamiliar.config import load_config, resolve_api_key
from unfamiliar.constants import InvestigationCategory
from unfamiliar.llm.context import CHARS_PER_TOKEN

# === CONFIGURATION ===
REPO_PATH = Path("~/Documents/source/lifeLevel").expanduser()
TEST_CATEGORIES = [
    InvestigationCategory.DEPENDENCIES,
]  # Just one category for quick test
# TEST_CATEGORIES = None  # Uncomment to test ALL 7 categories

# Cooldown between LLM phases (seconds). Prevents back-to-back calls
# from hitting rate limits on providers like GLM with strict RPM caps.
# Used for: briefing→mission phase gap, and passed to pipeline as category_cooldown.
_PHASE_COOLDOWN_SECONDS = 60

OUTPUT_FILE = Path(__file__).parent / "output.md"


class OutputWriter:
    """Writes to both console and a markdown file."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._lines: list[str] = []

    def heading(self, text: str, level: int = 1) -> None:
        md = f"{'#' * level} {text}"
        self._lines.append(f"\n{md}\n")
        if level <= 2:
            print(f"\n{'=' * 60}")
            print(text)
            print("=" * 60)

    def line(self, text: str = "", *, console: bool = True) -> None:
        self._lines.append(text)
        if console:
            print(f"  {text}" if text else "")

    def code_block(self, text: str, lang: str = "") -> None:
        """Write a fenced code block (file-only, not console)."""
        self._lines.append(f"\n```{lang}")
        self._lines.append(text)
        self._lines.append("```\n")

    def flush(self) -> None:
        self._path.write_text("\n".join(self._lines), encoding="utf-8")


def main() -> None:
    out = OutputWriter(OUTPUT_FILE)
    timestamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")

    out.heading("Unfamiliar Pipeline Test")
    out.line(f"**Timestamp:** {timestamp}")
    out.line(f"**Target repo:** `{REPO_PATH}`")

    # === PHASE 3: Static Analysis ===
    out.heading("Phase 3: Static Analysis", level=2)
    result = analyze_repository(REPO_PATH)

    out.line(f"Files: {len(result.files)}")
    out.line(f"Modules: {len(result.modules)}")
    out.line(f"Entry points: {len(result.entry_points)}")

    out.line()
    out.line("Top scored files:")
    for sf in result.scored_files[:5]:
        out.line(f"  {sf.path}: {sf.score} ({', '.join(sf.reasons)})")

    sizes = Counter(m.file_count for m in result.modules)
    out.line(f"Module size distribution: {dict(sorted(sizes.items()))}")

    singletons = sum(1 for m in result.modules if m.file_count == 1)
    out.line(f"Singleton modules: {singletons}")

    total_edges = sum(len(targets) for targets in result.import_graph.edges.values())
    out.line(f"Total import edges: {total_edges}")
    out.line(f"Edges per file: {total_edges / len(result.files):.2f}")

    if result.security.secrets:
        out.line(f"Potential secrets found: {len(result.security.secrets)}")
    if result.security.vulnerabilities:
        out.line(f"Vulnerabilities found: {len(result.security.vulnerabilities)}")

    # === Check for API key before LLM phases ===
    config = load_config()

    provider_override = os.environ.get("UNFAMILIAR_PROVIDER")
    if provider_override:
        config = config.model_copy(update={"provider": provider_override})

    model_override = os.environ.get("UNFAMILIAR_MODEL")

    try:
        api_key = resolve_api_key(config.provider, config)
        has_api_key = bool(api_key)
    except Exception:
        has_api_key = False

    out.line(f"Provider: {config.provider}")
    if model_override:
        out.line(f"Model override: {model_override}")

    if not has_api_key:
        out.line()
        out.line("No API key found. Skipping LLM phases (6 & 7).")
        out.line("To test full pipeline:")
        out.line("  ANTHROPIC_API_KEY=sk-ant-... python _planning/testing_script.py")
        out.line(
            "GLM_API_KEY=xxx UNFAMILIAR_PROVIDER=glm python _planning/testing_script.py"
        )
        out.flush()
        return

    # === PHASE 6: Briefing Generation ===
    out.heading("Phase 6: Briefing Generation", level=2)

    from unfamiliar.llm import create_chat_model, generate_briefing
    from unfamiliar.llm.context import build_briefing_context
    from unfamiliar.llm.providers.factory import get_effective_token_budget

    token_budget = get_effective_token_budget(config)
    out.line(f"Token budget: {token_budget:,}")

    # Build context to inspect what we're sending
    context = build_briefing_context(result, token_budget)
    context_chars = len(context)
    context_tokens = context_chars // CHARS_PER_TOKEN
    out.line(f"Context size: {context_chars:,} chars (~{context_tokens:,} tokens)")

    model = create_chat_model(config)
    out.line(f"Model class: {type(model).__name__}")

    # === Create a fresh model for missions to rule out client state issues ===
    mission_model = create_chat_model(config)
    out.line(f"Mission model class: {type(mission_model).__name__}")

    # Log max_tokens setting
    from unfamiliar.llm.providers.factory import _get_default_max_tokens

    out.line(f"Max output tokens: {_get_default_max_tokens()}")

    # Note: Context size logged above; full prompt content omitted for readability

    import logging

    logging.basicConfig(level=logging.WARNING)
    logging.getLogger("unfamiliar.llm").setLevel(logging.DEBUG)

    try:
        briefing_result = generate_briefing(
            result, model, token_budget=token_budget, provider_name=config.provider
        )
    except Exception as e:
        out.line(f"Briefing generation failed: {e}")
        _log_api_response_body(out, e)
        out.flush()
        return

    briefing = briefing_result.briefing

    out.heading("Briefing Result", level=3)
    out.line(f"Context tokens: ~{briefing_result.context_tokens_estimate:,}")
    out.line(f"Summary length: {len(briefing.summary)} chars")
    out.line(f"Tech stack: {briefing.tech_stack}")
    out.line(f"Modules described: {len(briefing.modules)}")

    if briefing.security_posture:
        out.line(f"Security posture: {briefing.security_posture[:200]}")

    out.line()
    out.line("**Full summary:**", console=False)
    out.code_block(briefing.summary)

    for i, mod in enumerate(briefing_result.modules):
        sec = " (security)" if mod.security_relevant else ""
        out.line(f"  [{i}] {mod.name}{sec}: {mod.description[:80]}", console=False)

    # === Cooldown before next LLM phase ===
    out.line(f"Cooldown {_PHASE_COOLDOWN_SECONDS}s before mission generation...")
    time.sleep(_PHASE_COOLDOWN_SECONDS)

    # === PHASE 7: Mission Generation (via production pipeline) ===
    out.heading("Phase 7: Mission Generation", level=2)

    from unfamiliar.llm.missions.pipeline import run_mission_pipeline

    # Create a FRESH model instance for missions to rule out client state issues
    # Some providers (like GLM) may have internal rate limit tracking that doesn't reset
    mission_model = create_chat_model(config)
    out.line(f"Created fresh model for missions: {type(mission_model).__name__}")

    categories_to_test = TEST_CATEGORIES or list(InvestigationCategory)
    out.line(f"Categories: {[c.value for c in categories_to_test]}")
    out.line(f"Token budget per category: ~{token_budget // 7:,}")

    # Use a temp directory for checkpoint since this is a test run
    campaign_dir = OUTPUT_FILE.parent / ".test_campaign"

    pipeline_result = run_mission_pipeline(
        analysis=result,
        briefing_result=briefing_result,
        model=mission_model,
        campaign_dir=campaign_dir,
        token_budget=token_budget,
        provider_name=config.provider,
        category_cooldown=_PHASE_COOLDOWN_SECONDS,
        categories=categories_to_test,
    )

    # Log results per category
    all_missions = []
    for category in categories_to_test:
        category_name = category.value
        out.heading(f"Category: {category_name}", level=3)

        if category_name in pipeline_result.category_missions:
            response = pipeline_result.category_missions[category_name]
            out.line(
                f"{len(response.missions)} missions, {len(response.chains)} chains"
            )

            # Log validation results if available
            if category_name in pipeline_result.category_validations:
                validation = pipeline_result.category_validations[category_name]
                if validation.warnings:
                    out.line(
                        f"Validation warnings: {len(validation.warnings)}",
                        console=False,
                    )

            # Log full mission details
            for mission in response.missions:
                out.line()
                out.line(f"### {mission.title}", console=False)
                out.line(f"**Difficulty:** {mission.difficulty}", console=False)
                if mission.prerequisite_titles:
                    out.line(
                        f"**Prerequisites:** {', '.join(mission.prerequisite_titles)}",
                        console=False,
                    )
                if mission.security_tag:
                    out.line("**Security relevant:** Yes", console=False)
                out.line()
                out.line(f"*{mission.narrative_intro}*", console=False)
                out.line()
                out.line(mission.description, console=False)
                out.line()
                out.line("**Files to investigate:**", console=False)
                for ref in mission.file_refs:
                    lines = (
                        f":{ref.line_start}-{ref.line_end}" if ref.line_start else ""
                    )
                    out.line(
                        f"- `{ref.file_path}{lines}` — {ref.description}", console=False
                    )
                out.line()
                out.line(
                    f"**Completion:** {mission.completion_condition}", console=False
                )
                out.line()
                out.line(f"*{mission.narrative_outro}*", console=False)

            all_missions.extend(response.missions)
        else:
            # Find matching error
            category_errors = [
                e for e in pipeline_result.errors if e.startswith(category_name)
            ]
            if category_errors:
                out.line(f"Failed: {category_errors[0]}")
            else:
                out.line("No results (category not in pipeline output)")

    # === Summary ===
    out.heading("Summary", level=2)
    out.line(f"Total missions generated: {len(all_missions)}")
    out.line(f"Categories completed: {len(pipeline_result.completed_categories)}/7")
    if pipeline_result.errors:
        out.line(f"Errors: {len(pipeline_result.errors)}")
        for error in pipeline_result.errors:
            out.line(f"  - {error}")

    difficulties = Counter(m.difficulty for m in all_missions)
    out.line(f"Difficulty breakdown: {dict(difficulties)}")

    roots = [m for m in all_missions if not m.prerequisite_titles]
    out.line(f"Root missions (no prereqs): {len(roots)}")

    out.flush()
    print(f"\nFull output written to: {OUTPUT_FILE}")


def _log_api_response_body(out: OutputWriter, exc: BaseException) -> None:
    """Walk the exception cause chain to find and log an HTTP response body."""
    current: BaseException | None = exc
    seen: set[int] = set()
    while current and id(current) not in seen:
        seen.add(id(current))
        resp = getattr(current, "response", None)
        if resp is not None:
            body = getattr(resp, "text", None)
            if body:
                out.line(f"API response body: {body[:500]}")
                return
        current = getattr(current, "__cause__", None) or getattr(
            current, "__context__", None
        )


if __name__ == "__main__":
    main()
