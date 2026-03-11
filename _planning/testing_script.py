#!/usr/bin/env python3
"""Tests the unfamiliar pipeline against a local project.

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
"""

from __future__ import annotations

import os
from collections import Counter
from pathlib import Path

from unfamiliar.analysis.orchestrator import analyze_repository
from unfamiliar.config import load_config, resolve_api_key
from unfamiliar.constants import DEFAULT_TOKEN_BUDGET, InvestigationCategory

# === CONFIGURATION ===
REPO_PATH = Path("~/Documents/source/lifeLevel").expanduser()
TEST_CATEGORIES = [
    InvestigationCategory.ARCHITECTURE
]  # Just one category for quick test
# TEST_CATEGORIES = None  # Uncomment to test ALL 7 categories

# Token estimation helper
CHARS_PER_TOKEN = 4  # Same as used in the app


def main() -> None:
    print("=" * 60)
    print("UNFAMILIAR PIPELINE TEST")
    print("=" * 60)

    # === PHASE 3: Static Analysis ===
    print("\n[Phase 3] Running static analysis...")
    result = analyze_repository(REPO_PATH)

    print(f"  Files: {len(result.files)}")
    print(f"  Modules: {len(result.modules)}")
    print(f"  Entry points: {len(result.entry_points)}")

    print("\n  Top scored files:")
    for sf in result.scored_files[:5]:
        print(f"    {sf.path}: {sf.score} ({', '.join(sf.reasons)})")

    # Module size distribution
    sizes = Counter(m.file_count for m in result.modules)
    print(f"\n  Module size distribution: {dict(sorted(sizes.items()))}")

    singletons = sum(1 for m in result.modules if m.file_count == 1)
    print(f"  Singleton modules: {singletons}")

    total_edges = sum(len(targets) for targets in result.import_graph.edges.values())
    print(f"  Total import edges: {total_edges}")
    print(f"  Edges per file: {total_edges / len(result.files):.2f}")

    # Security findings
    if result.security.secrets:
        print(f"\n  ⚠️  Potential secrets found: {len(result.security.secrets)}")
    if result.security.vulnerabilities:
        print(f"  ⚠️  Vulnerabilities found: {len(result.security.vulnerabilities)}")

    # === Check for API key before LLM phases ===
    config = load_config()

    # Allow provider override via environment variable
    provider_override = os.environ.get("UNFAMILIAR_PROVIDER")
    if provider_override:
        config = config.model_copy(update={"provider": provider_override})
        print(f"\n  Provider overridden to: {provider_override}")

    try:
        api_key = resolve_api_key(config.provider, config)
        has_api_key = bool(api_key)
    except Exception:
        has_api_key = False

    if not has_api_key:
        print("\n" + "-" * 60)
        print("No API key found. Skipping LLM phases (6 & 7).")
        print("\nTo test full pipeline:")
        print("  # Anthropic (default):")
        print("    ANTHROPIC_API_KEY=sk-ant-... python _planning/testing_script.py")
        print("  # GLM/Zhipu:")
        print("    GLM_API_KEY=xxx UNFAMILIAR_PROVIDER=glm python _planning/testing_script.py")
        print("-" * 60)
        return

    # === PHASE 6: Briefing Generation ===
    print("\n" + "=" * 60)
    print("[Phase 6] Generating codebase briefing...")
    print("=" * 60)
    print(f"  Token budget: {DEFAULT_TOKEN_BUDGET:,}")

    from unfamiliar.llm import create_chat_model, generate_briefing
    from unfamiliar.llm.context import build_briefing_context

    # Build context first to see what we're sending
    context = build_briefing_context(result, DEFAULT_TOKEN_BUDGET)
    context_chars = len(context)
    context_tokens = context_chars // CHARS_PER_TOKEN
    print(f"  Context size: {context_chars:,} chars (~{context_tokens:,} tokens)")

    # Show context preview
    preview_lines = context.split("\n")[:20]
    print("\n  Context preview (first 20 lines):")
    for line in preview_lines:
        print(f"    {line[:70]}{'...' if len(line) > 70 else ''}")
    print("  ...")

    model = create_chat_model(config)
    print(f"  Provider: {config.provider}")

    briefing_result = generate_briefing(result, model)
    briefing = briefing_result.briefing

    print(f"\n  Context tokens: ~{briefing_result.context_tokens_estimate:,}")
    print(f"  Summary ({len(briefing.summary)} chars):")
    # Wrap summary for display
    summary_lines = [
        briefing.summary[i : i + 60]
        for i in range(0, min(200, len(briefing.summary)), 60)
    ]
    for line in summary_lines:
        print(f"    {line}...")

    print(f"\n  Tech stack: {briefing.tech_stack}")
    print(f"  Modules described: {len(briefing.modules)}")

    if briefing.security_posture:
        print(f"  Security posture: {briefing.security_posture[:100]}...")

    # === PHASE 7: Mission Generation ===
    print("\n" + "=" * 60)
    print("[Phase 7] Generating investigation missions...")
    print("=" * 60)

    from unfamiliar.llm.missions.generator import generate_category_missions

    # Rough estimate of total context size for missions
    briefing_context_chars = len(briefing_result.briefing.summary or "")
    for mod in briefing_result.modules:
        briefing_context_chars += len(mod.name or "") + len(mod.description or "")
    mission_context_estimate = briefing_context_chars // CHARS_PER_TOKEN

    categories_to_test = TEST_CATEGORIES or list(InvestigationCategory)
    print(f"  Categories to generate: {[c.value for c in categories_to_test]}")
    print(f"  Token budget per category: ~{DEFAULT_TOKEN_BUDGET // 7:,}")
    print(f"  Briefing context (for missions): ~{mission_context_estimate:,} tokens")

    all_missions = []
    for category in categories_to_test:
        print(f"\n  Generating {category.value}...")
        try:
            response = generate_category_missions(
                analysis=result,
                briefing_result=briefing_result,
                category=category,
                model=model,
                previous_missions=[m.title_plain for m in all_missions],
            )

            print(
                f"    ✅ {len(response.missions)} missions, {len(response.chains)} chains"
            )

            for mission in response.missions[:3]:  # Show first 3
                prereq = (
                    f" (requires: {', '.join(mission.prerequisite_titles[:2])})"
                    if mission.prerequisite_titles
                    else ""
                )
                print(f"      • [{mission.difficulty}] {mission.title}{prereq}")

            if len(response.missions) > 3:
                print(f"      ... and {len(response.missions) - 3} more")

            all_missions.extend(response.missions)

        except Exception as e:
            print(f"    ❌ Failed: {e}")

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"  Total missions generated: {len(all_missions)}")
    print(f"  Categories tested: {len(categories_to_test)}")

    # Difficulty breakdown
    difficulties = Counter(m.difficulty for m in all_missions)
    print(f"  Difficulty breakdown: {dict(difficulties)}")

    # Root missions (no prerequisites)
    roots = [m for m in all_missions if not m.prerequisite_titles]
    print(f"  Root missions (no prereqs): {len(roots)}")


if __name__ == "__main__":
    main()
