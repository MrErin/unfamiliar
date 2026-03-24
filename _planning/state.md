# Project State

## Current Phase
Phase: 20
Status: complete
Last Updated: 2026-03-21

## Requirements Location
`_planning/requirements.md`

## Session Log
### 2026-03-21 (Phase 20 Complete)
- UA Testing: Complete
- Issues found and fixed:
  1. Ruff errors (8) — missing imports, line length, exception chaining
  2. Missing "cold case" alias for reopen command — added to film_noir/theme.py
  3. Missing CLI `reopen` command — added to cli.py with repo path argument
- Tests: 1059 passing (15 new Phase 20 tests)
- Linting: All checks pass
- Roadmap: Phase 19 and 20 marked complete
- Status: **MVP complete. Ready for v0.1.0 release.**

### 2026-03-19 (Build Session — Phase 20)
- Completed: Phase 20 build — Polish and Deferrals (11 tasks)
- All 9 deferred items from `deferred.md` addressed
- Created: `CampaignExistsError` exception for overwrite confirmation
- Added: `force: bool = False` parameter to `create_campaign()` with CLI confirm flow
- Added: `reopen_campaign()` function for re-opening closed cases
- Added: `count_by_campaign()` and `count_completed()` to MissionRepository
- Added: `colors`, `decorations`, `icons` fields to ThemeConfig with accessor methods
- Added: Film Noir decorative elements (dividers, bullets, status icons)
- Added: Decorative divider to command reference header
- Added: Detailed DEBUG logging to `_unlock_eligible_dependents()`
- Added: `_deduplicate_titles()` in validation layer for duplicate thematic titles
- Added: `reopen` command with "cold case" alias
- Created tests in `tests/test_tui_screens.py` and `tests/test_tui_widgets.py`
- Fixed: Various test file updates for new ThemeConfig fields
- Tests: 1044 passing
- Status: Build complete. Ready for review.
- Next: Clear context, run `/plan:review` for independent verification

### 2026-03-19 (Build Session — Phase 19)
- Completed: Phase 19 build — Tests for Phases 13-18 (10 tasks)
- Created: 8 new test files with 133 new tests
  - `test_campaign_discovery.py` — 19 tests for filesystem campaign discovery
  - `test_campaign_missions.py` — 17 tests for mission lifecycle (complete, unlock, start)
  - `test_campaign_progress.py` — 12 tests for progress aggregation across categories
  - `test_campaign_orchestrator.py` — 6 tests for campaign creation/resumption
  - `test_theme_config.py` — 10 tests for ThemeConfig, NarrativeConfig, registry
  - `test_command_router.py` — 31 tests for command parsing, aliases, arguments
  - `test_tui_queries.py` — 17 tests for query functions (header, status, missions, briefing)
  - `test_theme_prompts.py` — 13 tests for build_theme_prompt_vars, get_category_display_name
- Added: 8 new tests to existing `test_campaign_persister.py` (was 6, now 14)
- Tests: 1037 passing (904 existing + 133 new)
- Linting: 27 E501 (line length) warnings in test files — deferred as style-only
- Status: Build complete. Ready for review.
- Next: Clear context, run `/plan:review` for independent verification

### 2026-03-19 (Phase 18 Complete)
- UA Testing: Complete
- Issues found and fixed inline:
  1. Close campaign crash — `update(campaign_id, status=...)` → `update_status(campaign_id, status)` in `app.py:520`
  2. Rich markup syntax — `color('#c9a227')` → `#c9a227` in `app.py:531`
- Issues deferred to polish phase:
  - Modal keyboard navigation (arrow keys don't move button focus)
  - Keyboard shortcut to re-focus command input after Escape
  - Command reference header styling
  - Re-open closed case functionality
- Issues noted for investigation:
  - Duplicate thematic mission titles (LLM probabilistic)
  - Spurious campaign directories being created
- Deferrals updated in `deferred.md`
- Roadmap: Phase 18 marked complete
- Status: Phase 18 complete. Ready for Phase 19.
- Next: `/plan:phase 19` (tests for phases 13–18)

### 2026-03-19 (UA Testing in progress — Phase 18)
- Crash 1 fixed: `_close_campaign()` called `update(campaign_id, status=...)` → `update_status(campaign_id, status)` in `app.py:520`
- Crash 2 fixed: `_close_campaign()` used `color('#c9a227')` Rich markup syntax (invalid) → `#c9a227` in `app.py:531`
- Both crashes in the same function — close campaign now needs re-testing
- Status: ua-testing, awaiting user confirmation

### 2026-03-19 (Review Session — Phase 18)
- Reviewed: All 9 tasks completed correctly
- Verified: NarrativeConfig dataclass with tone, title_examples, intro_style, outro_style
- Verified: vocab()/alias() helper methods with safe fallback to key
- Verified: build_theme_prompt_vars() produces template vars from theme or fallback
- Verified: Theme threaded through orchestrator → pipeline → generator → prompt
- Verified: ContentArea and CommandReference accept ThemeConfig parameter
- Verified: All TUI text uses vocab() and alias() methods
- Verified: Command reference shows alias + description format
- Verified: Help shows man-page style reference with COMMANDS and KEYBOARD SHORTCUTS
- Verified: load_actionable_missions() returns IN_PROGRESS + AVAILABLE
- Verified: In-progress missions show [ACTIVE] status marker in list
- Verified: Resuming in-progress mission skips start_mission() call
- Tests: 904 passing
- Created: phase_summary.md, ua_testing.md
- Status: Ready for UA testing
- Next: User tests with real LLM, then `/plan:review` to close phase

### 2026-03-19 (Build Session — Phase 18)
- Completed: Phase 18 build — Film Noir Theme and Narrative (9 tasks)
- Created: NarrativeConfig dataclass with tone, title_examples, intro_style, outro_style
- Added: vocab() and alias() helper methods to ThemeConfig
- Populated: Film Noir narrative data in film_noir/theme.py
- Templatized: Mission prompts with theme variables (build_theme_prompt_vars)
- Threaded: Theme through pipeline (orchestrator → pipeline → generator → prompt)
- Updated: ContentArea and CommandReference to accept ThemeConfig
- Themed: All user-facing strings use vocabulary and aliases
- Redesigned: Command reference panel shows alias + description
- Redesigned: Help command shows man-page style reference
- Added: load_actionable_missions() to show IN_PROGRESS + AVAILABLE missions
- Fixed: In-progress missions can be resumed without error
- Files changed:
  - `tui/themes/__init__.py`: Added NarrativeConfig, vocab()/alias() methods
  - `tui/themes/film_noir/theme.py`: Added _NARRATIVE constant
  - `llm/missions/prompts.py`: Templatized with theme variables, build_theme_prompt_vars()
  - `llm/missions/generator.py`: Added theme_config parameter
  - `llm/missions/pipeline.py`: Added theme_config parameter
  - `campaign/orchestrator.py`: Loads theme, passes to pipeline
  - `tui/widgets/content.py`: Uses vocab() in all show_* methods
  - `tui/widgets/command_ref.py`: Shows alias + description
  - `tui/app.py`: Uses themed aliases in all user-facing strings
  - `tui/queries.py`: Added load_actionable_missions()
- Tests: 904 passing
- Linting: All checks pass
- Status: Build complete. Ready for review.
- Next: Clear context, run `/plan:review` for independent verification

### 2026-03-18 (Build Session — Phase 17)
- Completed: Phase 17 build — TUI Screens and Interaction Flows (8 tasks)
- Fixed Bug: `complete_mission()` return type — changed from `tuple[int, list[int]]` to `CompletionResult` dataclass
- Created: Mission list cache (`_mission_list_cache`) for selection by number
- Implemented: `next <N>` and `mission <N>` commands with cache validation
- Implemented: Session resume flow with in-progress mission detection and contextual welcome
- Created: `tui/screens/` package with `ConfirmModal` for confirmations
- Implemented: End campaign confirmation modal with campaign status update
- Implemented: Quit confirmation when mission in progress
- Added: Toast notifications for state changes (started, completed, unlocked)
- Fixed: Error handling with `MissionStatusError` catching throughout
- Fixed: Cache invalidation on status-changing commands
- Updated: Hint text in ContentArea for clearer instructions
- Files changed:
  - `campaign/missions.py`: Fixed return type, added CompletionResult import
  - `tui/app.py`: Full implementation of all 8 tasks
  - `tui/commands.py`: Updated next/mission commands to accept args
  - `tui/widgets/content.py`: Updated hint text
  - `tui/screens/__init__.py`: Created exports
  - `tui/screens/confirm.py`: Created ConfirmModal
- Tests: 903 passing
- Linting: All checks pass
- Status: Build complete. Ready for review.
- Next: Clear context, run `/plan:review` for independent verification

### 2026-03-18 (UA Confirmation — Phase 16)
- UA Testing: Complete
- Issues found and fixed during testing:
  1. CSS variable resolution — removed DEFAULT_CSS from widgets (variables only in noir.tcss)
  2. Widget lifecycle timing — parent on_mount fires before children exist, fixed with call_after_refresh()
  3. Rich style string syntax — changed `color('#hex')` to `#hex` in style strings
  4. Widget method naming — renamed `_render()` to `_update_children()` (collision with Textual internal)
- Interface contract updates documented in ua_testing.md for future reference
- Tests: 903 passing
- Status: Phase complete. All good.

### 2026-03-18 (Review Session — Phase 16)
- Reviewed: All 11 tasks completed correctly
- Verified: Test fixture script seeds realistic campaign data
- Verified: Theme system with Film Noir theme (10 aliases, 17 vocabulary terms, 325-line TCSS)
- Verified: View data models (10 frozen dataclasses, no DB/Textual deps)
- Verified: Query layer (7 functions bridging DB to view data)
- Verified: Custom widgets (InvestigationHeader, CommandReference, ContentArea, CommandInput)
- Verified: Command router (10 commands, multi-word alias support)
- Verified: Main app (layout composition, 10 command handlers, key bindings)
- Verified: CLI integration (_launch_tui helper, investigate/resume now launch TUI)
- Tests: 903 passing
- Created: phase_summary.md, ua_testing.md
- Status: Ready for UA testing
- Next: User tests TUI with seeded campaign, then `/plan:review` to close phase

### 2026-03-18 (Build Session — Phase 16)
- Completed: Phase 16 build — TUI Layout, Widgets, and Command Routing (11 tasks)
- Created: Test fixture script (`_planning/fixtures/seed_test_campaign.py`)
- Created: Theme system with Film Noir theme
  - `tui/themes/__init__.py`: ThemeConfig dataclass, get_theme, register_theme
  - `tui/themes/film_noir/theme.py`: FILM_NOIR_THEME constant with aliases and vocabulary
  - `tui/themes/film_noir/noir.tcss`: Film Noir TCSS stylesheet
- Created: View data models (`tui/views.py`)
  - HeaderData, CommandInfo, FileRefData, MissionSummary, MissionDetail
  - CategoryProgressData, ChainSummary, StatusData, BriefingData, CompletionData
- Created: Data query layer (`tui/queries.py`)
  - load_header_data, load_status_data, load_available_missions
  - load_mission_detail, load_briefing_data, load_chain_summaries
- Created: Custom widgets
  - `tui/widgets/header.py`: InvestigationHeader
  - `tui/widgets/command_ref.py`: CommandReference
  - `tui/widgets/content.py`: ContentArea with show_* methods
  - `tui/widgets/command_input.py`: CommandInput with CommandSubmitted message
- Created: Command router (`tui/commands.py`)
  - CommandRouter with parse() and get_commands()
  - 10 canonical commands with themed aliases
- Created: Main app (`tui/app.py`)
  - UnfamiliarApp with layout composition
  - Command handlers for all 10 commands
  - Key bindings (q, ?, escape)
- Updated: CLI integration (`cli.py`)
  - investigate command now launches TUI
  - resume command now launches TUI
  - Added _launch_tui helper function
- Tests: 903 passing
- Linting: All checks pass
- Status: Build complete. Ready for review.
- Next: Clear context, run `/plan:review` for independent verification

### 2026-03-18 (Review Session — Phase 15)
- Reviewed: All phase 15 code (pipeline.py, validation.py, persister.py, prompts.py, structured.py)
- Verified: All 8 tasks completed correctly
- **UX fix applied:** CLI message "0/46 missions available" was confusing — showed completed/total but sounded like "0 available". Fixed to show clear breakdown:
  - `{available} available to start`
  - `{locked} locked (complete prerequisites to unlock)`
  - `{completed} completed` (if any)
- **Noise reduction:** Line clamping warnings moved to DEBUG level; only real issues (missing files, broken chains) surface at WARNING
- **Prompt improvement:** Added "Conservative line numbers" instruction to reduce LLM hallucinations
- Tests: 903 passing
- Linting: All checks pass
- Created: phase_summary.md, ua_testing.md
- Status: Ready for UA testing
- Next: User tests with real LLM, then `/plan:review` to close phase

### 2026-03-18 (Build Session — Phase 15)
- Completed: Phase 15 build — Pipeline Output Quality (8 tasks)
- Fixed Bug 1: Validated data now wired into persistence
  - `pipeline.py`: After validation, replaces response.missions/chains with validated versions
  - Ensures persister receives cleaned data (fixed prerequisites, clamped lines)
- Fixed Bug 2: Chain-mission links now handle Film Noir titles
  - `validation.py`: `_validate_chains()` normalizes Film Noir titles to title_plain
  - `persister.py`: `_persist_category_chains()` has fallback lookup via Film Noir title
  - `prompts.py`: Added explicit instruction that chain mission_titles MUST use title_plain
- Fixed Bug 3: Truncation recovery now preserves chains
  - `structured.py`: Added `_find_last_complete_object()` with array boundary check
  - `structured.py`: Added `_recover_chains_from_text()` for chain extraction
  - Both `_recover_truncated_json` and `_recover_truncated_json_with_info` use chain recovery
- Tests: 903 tests passing
- Linting: All ruff checks pass
- Status: Build complete. Ready for review.
- Next: Clear context, run `/plan:review` for independent verification

### 2026-03-18 (Phase Shift — Pipeline Output Quality)
- Trigger: First successful pipeline run produced 40 missions but 0 available, all chain links broken
- Root causes identified:
  1. Validated data not wired into persistence (validation runs then results discarded)
  2. Chain `mission_titles` uses Film Noir titles instead of `title_plain` (LLM prompt gap + no fallback matching)
  3. JSON truncation recovery drops all chain data (`"chains": []`)
- Scope: All three bugs + prompt tuning for validation warning reduction
- Phase 14 marked complete; remaining review folded into Phase 15 review cycle
- Created: `phases/15-pipeline-output-quality/phase_shift_requirements_phase15.md`
- Updated: Roadmap — inserted Phase 15, renumbered 16-20
- Status: Requirements complete. Ready for `/plan:phase 15`
- Next: Plan and build output quality fixes

### 2026-03-18 (Review Session — Phase 14)
- Reviewed: All phase 14 code (config.py, factory.py, structured.py, retry.py, tests)
- **Bug found and fixed:** `retry.py` exhausted-retries branch used `str.append()` (invalid) — crashes with `AttributeError` whenever a real HTTP 429 response has a body (always). Fixed to `+=`. Removed duplicate `break`.
- **Phase 14 core confirmed working:** New traceback goes through `langchain_openai`, not `langchain_community/zhipuai`. JWT→Bearer auth switch is live.
- **429 still ongoing:** GLM rate-limits even via OpenAI-compatible endpoint with Bearer auth. New hypothesis: GLM may have separate (lower) quotas for Structured Outputs API (`response_format` JSON schema), which is now used since `ChatZhipuAI` was removed from `_NO_TOOL_CALLING_MODELS`.
- **Test gap noted:** Exhausted-retries test uses synthetic exception without `response.text`; body is always None, bug was invisible. Phase 18 should add a test with a realistic HTTP exception that has a response body.
- Investigation steps documented in `ua_testing.md` and `user_feedback.md`
- Updated: `llm_integration_notes.md` with current state (was still describing old ChatZhipuAI path)
- Next: User runs investigation steps from `ua_testing.md`

### 2026-03-18 (Phase Shift — Provider-Agnostic Factory)
- Trigger: GLM 429 errors traced to `ChatZhipuAI` legacy JWT authentication
- Root cause: LangChain community package sends JWT token instead of `Bearer` API key, likely routing to wrong rate-limit tier
- Solution: Replace `ChatZhipuAI` with `init_chat_model(model_provider="openai", base_url=...)` — same auth method as working agentic tools
- Scope: Config-driven provider/model selection, single factory code path, drop GLM-specific max_tokens, add `langchain-openai`, remove `pyjwt`
- Includes: Interface contracts for inter-phase code (commits bb4077d through f409239)
- Created: `phase_shift_requirements_phase14.md` with full scope
- Updated: Roadmap — inserted Phase 14, renumbered 15-19
- Decisions: Built-in provider registry + config overrides; generous optional max_tokens ceiling; keep retry/truncation logic unchanged
- Status: Ready for `/plan:phase 14`
- Next: User installs `langchain-openai` on host, then plan and build

### 2026-03-18 (Review Session — Phase 13)
- Reviewed: All campaign module code (types, discovery, persister, missions, progress, orchestrator)
- Created: phase_summary.md, user_feedback.md
- Updated: ua_testing.md with issue documentation
- **Issue found:** Dead code in discovery.py lines 145-153 (first SQL query uses wrong enum and result is discarded)
- Status: Approved with minor issue documented. Phase complete.
- Next: `/plan:phase 14` for TUI implementation

### 2026-03-18 (Build Session — Phase 13)
- Completed: Phase 13 build — Campaign orchestration and CLI commands (9 tasks)
- Created: 6 new modules in campaign/ package
  - `campaign/types.py`: CampaignInfo, PersistResult, CompletionResult, CategoryProgress, CampaignProgress dataclasses
  - `campaign/discovery.py`: discover_campaigns() with orphan detection
  - `campaign/persister.py`: persist_briefing_data(), persist_pipeline_data() for LLM→DB mapping
  - `campaign/missions.py`: complete_mission(), unlock_mission(), start_mission() lifecycle functions
  - `campaign/progress.py`: get_campaign_progress() for computing completion stats
  - `campaign/orchestrator.py`: create_campaign(), resume_campaign() main entry points
- Updated: `cli.py` — All placeholder stubs replaced with real implementations
- Updated: `campaign/__init__.py` — Public API exports
- Fixed: CLI calling get_campaign_progress with wrong signature (Path vs CampaignDB, campaign_id)
- Fixed: Test missing CampaignStatus import
- Tests: 888 tests passing
- Coverage: 81% overall, 33% on campaign module (orchestration code requires integration tests)
- Status: Complete. Ready for user review.
- Next: User review of Phase 13, then `/plan:phase 14` for TUI implementation

### 2026-03-18 (Planning Session — Phase 13)
- Completed: Phase 13 plan — Campaign orchestration and CLI commands (9 tasks)
- Scope: Campaign lifecycle wiring (create, resume, list, complete, progress)
- New files planned: `campaign/types.py`, `campaign/discovery.py`, `campaign/persister.py`, `campaign/missions.py`, `campaign/progress.py`, `campaign/orchestrator.py`
- Updated file: `cli.py` (replace all placeholders), `campaign/__init__.py` (exports)
- Interface contracts: 7 functions (discover_campaigns, persist_briefing_data, persist_pipeline_data, complete_mission, unlock_mission, get_campaign_progress, create_campaign, resume_campaign)
- Deferred: TUI launch to Phase 14-15. CLI commands print status text for now.
- CLEANUP-002 addressed: `get_missions_for_module` documented as TUI dependency
- Status: Plan complete. Ready for user approval.
- Next: User approves, then `/plan:build 13`

### 2026-03-18 (Documentation Sync — Post-Phase 12 Commits)
- Synced: Documentation updated to reflect 4 commits made outside formal phase process
- Commits covered: `92d2e8a`, `bb4077d`, `7f41888`, `45bd158`, `8eb9a09`
- **Debt resolved (CLEANUP-001):** `generate_category_missions_multi` wired into pipeline — `pipeline.py` now imports and calls multi-call generator
- **Debt resolved (QUALITY-001):** `create_structured_chain` moved to module-level import in `generator.py`
- **Debt resolved (QUALITY-002):** Mutable default arg replaced with `functools.partial` in `generator.py`
- **Debt resolved (QUALITY-003):** Pipeline `except Exception` narrowed to `AuthenticationError`, `MissionGenerationError`, `TimeoutError`; checkpoint save narrowed to `OSError | sqlite3.Error`
- **Debt resolved (QUALITY-004):** Duplicate `:param` block removed from pipeline docstring
- **Debt resolved (QUALITY-005):** `get_retry_delay` moved to module-level import in `retry.py`
- **Debt partially resolved (QUALITY-006):** `pipeline.py` type-ignore now has justification; model files and `retry.py` still need justification comments
- **Additional fixes:** Deferred imports removed from `factory.py` (`resolve_api_key`, `ChatZhipuAI`, `SqliteSaver`, `sqlite3`); structured.py logging improved in recovery paths
- **Pipeline enhancement:** `run_mission_pipeline()` now accepts `categories` parameter for subset processing
- **GLM config overhaul (unstaged):** `glm-4` → `glm-4-flash` default, retry 30s → 2s, token budget cap removed, model-family-aware `_get_default_max_tokens()`
- New test files: `test_config.py`, `test_llm_briefing.py`, `test_llm_context.py`, `test_llm_structured.py`, `test_mission_validation_prereqs.py` (expanded)
- Tests: 890 passing in ~7s
- Updated: `technical_debt.md`, `deferred.md`, `roadmap.md`
- Next: User decides on Phase 13 (campaign orchestration & CLI) or addresses remaining QUALITY-006/007

### 2026-03-14 (Build Session — Phase 12)
- Completed: Phase 12 build — Test reset & coverage (7 tasks)
- Created: `tests/test_llm_structured.py` — 35 tests for llm/structured.py
- Added: 8 tests for `get_retry_delay()` to test_llm_provider.py
- Added: 6 tests for `get_effective_token_budget()` to test_llm_provider.py
- Added: 6 tests for `generate_category_missions_multi()` to test_mission_generator.py
- Total: 55 new tests (780 total, up from 725)
- Coverage: TruncationResult, detect_truncation, _extract_json, create_structured_chain, get_retry_delay, get_effective_token_budget, generate_category_missions_multi
- Tests: 780 tests passing
- Status: Complete. Ready for user review.
- Next: User review of Phase 12, then `/plan:phase 13` for TUI implementation

### 2026-03-14 (Planning Session — Phase 12 Final)
- Completed: Phase 12 plan — Test reset & coverage (7 tasks)
- Source: contracts.md from Phase 11
- Scope: New test file for structured.py (~25 tests), additions to provider/mission tests (~25 tests)
- New test file: `tests/test_llm_structured.py` — detect_truncation, TruncationResult, _extract_json, create_structured_chain
- Additions: get_retry_delay, get_effective_token_budget, generate_category_missions_multi
- Test rules: All 6 rules from my-style/testing.md enforced
- Expected: 50-65 new tests total
- Status: Plan complete. Ready for user approval.
- Next: User approves, then `/plan:build 12`

### 2026-03-14 (Planning Session — Phase 12)
- Completed: Phase 12 plan — Test reset & coverage (7 tasks)
- Identified: Major test gaps from Phase 10 — llm/structured.py has NO tests
- Identified: Missing tests for get_retry_delay, get_effective_token_budget, generate_category_missions_multi
- Scope: New test file for structured output (~30 tests), additions to existing files (~25 tests)
- Test rules: All 6 rules from Phase 8 enforced
- Status: Plan complete. Ready for user approval.
- Next: User approves, then `/plan:build 12`

### 2026-03-14 (Planning Session — Phase 11)
- Completed: Phase 11 plan — Interface contract generation (7 tasks)
- Generated: 5 interface contracts appended to plan.md:
  - LLM Core (exceptions, retry, context)
  - LLM Structured Output (JSON parsing, TruncationResult)
  - LLM Providers (factory, retry delays, token budgets)
  - LLM Briefing (briefing generation)
  - LLM Missions (mission pipeline, validation)
- Coverage: All 22 public functions, 11 Pydantic models, 6 dataclasses
- Phase 10 changes included: provider-specific delays, truncation resume, multi-call generation
- Output: ~800 lines of interface specifications in plan.md
- Status: Plan complete. Ready for user approval.
- Next: User reviews contracts, then `/plan:phase 12` (test reset)

### 2026-03-14 (Deferral Decision — GLM Timeouts)
- Analyzed: 9 output files (8-16) from post-Phase 10 testing
- Finding: Pipeline code is correct; GLM read timeouts are external API reliability issues
- Finding: Longer retry delays don't help — same request succeeds 10-60 min later
- Decision: Defer timeout investigation to `deferred.md`
- Decision: Defer retry delay reduction (user request) to `deferred.md`
- Status: Phase 10 complete. Ready for Phase 11 planning.
- Next: User archives Phase 10 docs, then `/plan:phase 11`

### 2026-03-14 (Build Session — Phase 10)
- Completed: Phase 10 build — Pipeline stabilization (9 tasks)
- Fixed: Duplicate MissionGenerationError class shadowing import
- Fixed: Missing imports for detect_truncation, MissionItemResponse, ChainResponse
- Fixed: Duplicate constants removed, B023 loop variable binding issue
- Fixed: Line length linting issues across 6 files
- **Post-build fix 1:** `provider_name` not passed to `generate_briefing()` or testing script
  - Added `provider_name` param to `generate_briefing()` in briefing/generator.py
  - Updated testing_script.py to pass `provider_name=config.provider` to both functions
- **Post-build fix 2:** Schema validation errors not retried (Output 7)
  - Added "did not match expected schema" and "validation error" to transient patterns in retry.py
  - Added 2 new tests for schema validation retry behavior
- Tests: 725 tests passing
- Status: Complete. Ready for user verification with real LLM.
- Next: User runs testing_script.py with GLM, then `/plan:phase 11`

### 2026-03-13 (Planning Session — Phase 10)
- Completed: Phase 10 plan — Pipeline stabilization (9 tasks)
- Verified: All 13 fixes from test_pipeline_issue.md are present in codebase
- Added: Task 0 to audit testing script for duplicate logic that masks app issues
- Scope: Multi-call mission generation, truncation resume, provider-aware retry delays, tokens_used bug fix
- Interface contracts: Defined for get_retry_delay, TruncationResult, detect_truncation, generate_category_missions_multi
- Clarification: Agent verifies via mocks only; user verifies via real LLM calls
- Status: Ready for `/plan:build 10`
- Next: Execute Phase 10 build

### 2026-03-13 (Phase Shift — Pipeline Stabilization & Test Reset)
- Trigger: Pipeline unreliable with GLM (rate limits, JSON truncation); code changes outside formal build process
- Analyzed: Commits 5e48e7e, ff3bc06, 899fe8b — 735+ lines added without formal plans
- Analyzed: test_pipeline_issue.md — 13 fixes may or may not be complete
- Decision: 3-phase insertion (10: stabilization, 11: contracts, 12: test reset)
- Created: `phase_shift_requirements_phase10.md` with full scope
- Updated: Roadmap — inserted Phases 10-12, renumbered 13-18
- Updated: deferred.md — added static mission data for UI iteration
- Status: Ready for `/plan:phase 10`
- Next: Plan and build stabilization phase

### 2026-03-13 (Review Session — Phase 9)
- Reviewed: All phase 9 code (filters package, config changes, discovery/orchestrator wiring)
- Verified: 723 tests passing, all linting checks pass
- Created: phase_summary.md, user_feedback.md
- Status: Approved by user. Phase 9 complete.
- Next: `/plan:phase 10` for pipeline stabilization

### 2026-03-13 (Build Session — Phase 9)
- Completed: Phase 9 build — Analysis filtering at discovery phase (9 tasks)
- Created: `analysis/filters/` package with:
  - `patterns.py`: FileFilter class with 5-layer filter order
  - `gitignore.py`: GitIgnoreSpec loader
  - `__init__.py`: Package exports
- Updated: `config.py` — Added RepoFilterConfig and load_repo_filter_config()
- Updated: `analysis/models.py` — Added excluded_count field to AnalysisResult
- Updated: `analysis/discovery.py` — discover_files() now returns tuple (files, excluded_count)
- Updated: `analysis/orchestrator.py` — Creates FileFilter, loads gitignore, passes to discovery
- Updated: `analysis/__init__.py` — Exports FileFilter
- Fixed: Test files updated for new discover_files() return type (tuple)
- Fixed: pathspec deprecation warning (use 'gitignore' pattern instead of GitWildMatchPattern)
- Tests: 723 tests passing
- Status: Complete. Ready for user review.
- Next: User review of Phase 9, then `/plan:phase 10` for pipeline stabilization

### 2026-03-13 (Phase Shift — Analysis Filtering)
- Trigger: Pipeline inefficiency from 81 non-code files causing token bloat and 429 errors
- Approved: Option E — aggressive filtering at discovery phase
- Decisions: Aggressive defaults, per-repo config in `~/.unfamiliar/repos/<hash>/config.yaml`, pathspec for .gitignore
- Created: `phase_shift_requirements_phase9.md` with full scope
- Updated: Roadmap — inserted Phase 9, renumbered phases 10-15
- Status: Ready for `/plan:phase 9`
- Next: Plan and build analysis filtering before campaign orchestration

### 2026-03-11 (Build Session — Phase 8.5)
- Completed: Phase 8.5 build — chmod removal, mock fixes, cleanup (7 tasks)
- Removed: All chmod calls from source (config.py, connection.py, db/__init__.py)
- Removed: Config-file API key support — env vars only now
- Removed: Dead helpers (mock_chat_model, mock_briefing_chain) from conftest
- Fixed: Mission generator tests to use mock_mission_chain
- Fixed: time.sleep patch target from generator to retry module
- Cleared: .hypothesis/ cache to fix flaky property tests
- Tests: 717 tests passing across all test files
- Status: Complete. Ready for Phase 9.
- Next: `/plan:phase 9` for campaign orchestration and CLI commands

### 2026-03-11 (Planning Session — Phase 8.5)
- Analyzed: 27-28 remaining test failures (8 chmod, 19 mock, 1 flaky)
- Decision: Remove all chmod from codebase, remove config-file API key support, env vars only
- Decision: chmod seccomp stays blocked — app no longer needs it
- Created: `phases/8.5-phase-8-fixes/plan.md` (7 tasks)
- Created: `lessons.md` with 5 lessons from Phase 8 debugging
- Created: `phases/8-tests-phases-6-7/phase-fixes.md` (detailed fix analysis)
- Updated: `deferred.md` — chmod item resolved
- Updated: `action_plan.md` — A2 marked resolved
- Status: Plan ready for `/plan:build 8.5`
- Next: Execute Phase 8.5, then Phase 9 planning

### 2026-03-10 (Review Session — Phase 8)
- Completed: Phase 8 review — Tests for Phases 6-7 (LLM pipeline)
- Fixed: 6 issues found during test execution
  - Patch location: `resolve_api_key` moved from factory to config
  - Path traversal test: updated assertion for either "Path traversal" or "File not found"
  - Root guarantee test: updated assertion for implicit root creation
  - Hypothesis health check: added suppress for function-scoped fixture
  - Implementation bug: `line_end=0` not fixed before swap (found by property test)
  - LangChain mocking: created helper for patching prompts (pipe operator issue)
- Created: All phase artifacts (phase_summary.md, ua_testing.md, user_feedback.md)
- Tests: 298 tests passing across 12 test files
- Status: Complete. Ready for Phase 9.
- Next: `/plan:phase 9` for campaign orchestration and CLI commands

### 2026-03-08 (Build Session — Phase 7)
- Completed: Phase 7 build — Mission generation pipeline (9 tasks)
- Created: 7 new modules in llm/missions/ package
  - `llm/missions/schemas.py`: Pydantic models for LLM structured output (MissionFileRefResponse, MissionItemResponse, ChainResponse, CategoryMissionsResponse)
  - `llm/missions/prompts.py`: MISSION_PROMPT ChatPromptTemplate with Film Noir theming
  - `llm/missions/context.py`: Category-specific context builder (build_mission_context, build_module_descriptions)
  - `llm/missions/generator.py`: generate_category_missions() with retry handling
  - `llm/missions/validation.py`: Validation and auto-fix (validate_file_refs, validate_prerequisites, validate_category_missions)
  - `llm/missions/pipeline.py`: LangGraph pipeline with SQLite checkpointing (run_mission_pipeline, CATEGORY_ORDER)
  - `llm/missions/__init__.py`: Package exports
- Updated: `llm/exceptions.py` — Added MissionGenerationError with category and attempts attributes
- Updated: `llm/__init__.py` — Added mission pipeline exports
- Verified: Ruff linting passes on all new code
- Verified: Python syntax via py_compile
- Security: File path traversal validation, line range clamping, no API keys in logs/checkpoints
- Artifacts: plan.md (security checklist complete), ua_testing.md, user_feedback.md, phase_summary.md created
- Status: Complete. Ready for user review.
- Next: User review of Phase 7, then `/plan:phase 8` for testing phase

### 2026-03-07 (Build Session — Phase 6)
- Completed: Phase 6 build — LLM integration layer (10 tasks)
- Created: 10 new modules in llm/ package
  - `llm/__init__.py`: Public API exports
  - `llm/exceptions.py`: Exception hierarchy (LLMError, ProviderError, AuthenticationError, BriefingGenerationError, TokenBudgetExceededError)
  - `llm/retry.py`: Exponential backoff retry utilities
  - `llm/context.py`: Context builder (AnalysisResult → LLM text)
  - `llm/providers/__init__.py`: Provider package exports
  - `llm/providers/factory.py`: create_chat_model() factory for Anthropic and GLM
  - `llm/briefing/__init__.py`: Briefing package exports
  - `llm/briefing/schemas.py`: BriefingResponse, ModuleDescription Pydantic models
  - `llm/briefing/prompts.py`: BRIEFING_PROMPT ChatPromptTemplate
  - `llm/briefing/generator.py`: generate_briefing() orchestrator
- Updated: `pyproject.toml` — Added langchain>=0.3, langchain-community>=0.3
- Verified: Ruff linting passes on all new code
- Note: mypy not available in environment; syntax validated via py_compile
- Artifacts: plan.md (updated with security checklist), ua_testing.md, user_feedback.md, phase_summary.md created
- Status: Complete. Ready for user review.
- Next: User review of Phase 6, then `/plan:phase 7` for mission generation

### 2026-03-07 (Build Session — Phase 5.5)
- Completed: Phase 5.5 — technical debt and test gap reset (13 tasks)
- **Tech debt fixed:**
  - Issue 10: Fixed `tier` type annotation → `Literal["basic", "enhanced"]`, removed `# type: ignore`
  - Issue 12: Replaced `contextlib.suppress(ValueError)` with logged warning in `file_snapshot.py`
  - Issue 13: Cached `Parser()` at instance level in JS and TS adapters (`__init__` constructors)
  - Issue 2: Removed `_BASE_DIR` module-level constant; `load_config()` and `get_campaign_dir()` accept injectable `base_dir` param
- **Test smells fixed:**
  - SMELL-001: Added structural assertions to `test_idempotent_double_init` (tables intact, no duplicate meta rows)
  - SMELL-002: Replaced mirror test `test_all_4_signals_additive_to_200` with behavioral `test_all_4_signals_combined_higher_than_any_single`
  - SMELL-004: Replaced tautological hash test with behavioral `test_different_repos_produce_different_dirs`
- **Test gaps filled:**
  - GAP-003: Added 6 tests for `PythonAdapter._detect_app_type` (Flask, FastAPI, Typer, attribute access, Django non-match, plain code)
  - GAP-004: Added 5 tests for `CampaignRepository.update()` and `ModuleRepository.update()` (field changes, preservation, timestamps)
  - GAP-005: Added 2 tests for `MissionRepository.get_missions_for_module()` (linked missions, empty case)
  - GAP-006: Added 3 tests for `FileSnapshotRepository.get_by_path()` (found, not found, cross-campaign scoping)
  - GAP-007: Added 6 tests for `ChainRepository` gaps: `create_many()`, `get()`, `get_by_campaign()` (with field assertions, ordering, empty case)
- Updated: `test_config.py` tests now use injectable `base_dir` param instead of patching `_BASE_DIR`
- Linting: All modified source and test files pass ruff (pre-existing TC003 issues in 2 test files noted, not introduced)
- Artifacts: plan.md, ua_testing.md, user_feedback.md, phase_summary.md created
- Status: Complete. Ready for Phase 6.

### 2026-03-03 (Review Session — Phase 5)
- Fixed: `connection.py` chmod bug — `Path("")` from `:memory:` DB resolved to cwd, stripping execute bit
- Fixed: `test_scoring.py` — entry_points type mismatch (EntryPoint objects vs list[dict]), missing token_budget arg, sort order test wiring
- Fixed: `test_security.py` — 12 failures from patching lazy imports at wrong target (module vs source)
- Fixed: `test_treesitter_utils.py` — id() reuse for tree-sitter cursor nodes
- Fixed: `test_db_connection.py` — sqlite_sequence not in expected table set
- Installed: PreToolUse hook (`block-dangerous.py`) and deny rules for chmod/chown/sudo/etc
- Verified: 255 tests pass, directory permissions intact after run
- Artifacts: ua_testing.md updated, user_feedback.md populated, phase_summary.md rewritten
- Status: Awaiting user approval

### 2026-03-03 (Review Session — Phase 4)
- Fixed: Issue 1 - Verified traverse() is correct, tested with tree-sitter (no duplicates)
- Fixed: Issue 2 - Removed duplicated _traverse() and _get_node_text() from JavaScriptAdapter
- Fixed: Issue 3 - Corrected is_verified filter semantics in secrets.py
- Fixed: Issue 4 - _scan_requirements_txt now returns errors like other scan functions
- Verified: All ruff/mypy checks pass on modified files
- Verified: End-to-end analysis works (43 files parsed, security results populated)
- Status: Approved. Phase 4 complete.
- Next: `/plan:phase 5` for test phases

### 2026-03-03 (Build Session — Phase 4)
- Completed: Phase 4 build — TypeScript/JavaScript adapters + security analysis
- Created: 6 new modules
  - `analysis/adapters/_treesitter_utils.py`: Shared tree-sitter parsing utilities
  - `analysis/adapters/typescript_adapter.py`: TypeScript adapter (.ts, .tsx)
  - `analysis/adapters/javascript_adapter.py`: JavaScript adapter (.js, .jsx)
  - `analysis/security/secrets.py`: Secret detection using detect-secrets
  - `analysis/security/vulnerabilities.py`: CVE scanning via pip-audit/npm audit
- Updated:
  - `pyproject.toml`: Added tree-sitter-javascript, tree-sitter-typescript
  - `analysis/models.py`: Added SecretFinding, VulnerabilityFinding, SecurityResult
  - `analysis/adapters/__init__.py`: Export all adapters
  - `analysis/adapters/python_adapter.py`: Register all adapters in create_default_registry()
  - `analysis/orchestrator.py`: Add Stage 9 security scanning
  - `analysis/security/__init__.py`: Export security functions
- Verified: All ruff/mypy checks pass on new code
- Verified: End-to-end analysis works with security results
- Note: Pre-existing line length issues in db/repositories/ (Phase 2) not fixed
- Artifacts: ua_testing.md, user_feedback.md created
- Next: User review of Phase 4, then `/plan:phase 5` for test phases

### 2026-03-03 (Planning Session — Phase 4)
- Completed: Phase 4 plan — TypeScript/JavaScript tree-sitter adapters + security analysis (10 tasks)
- Research: tree-sitter Python API v0.23+ (grammar packages, node types, traversal patterns)
- Research: detect-secrets programmatic API (SecretsCollection, scan_file/scan_files)
- Research: pip-audit subprocess + JSON output, npm audit subprocess + JSON output
- Interface contracts written for: shared tree-sitter utils, TypeScript adapter, JavaScript adapter, secret detection, vulnerability scanning, security data structures
- Property-based testing candidates identified for Phase 5
- Next: Review plan, then `/plan:build` to execute

### 2026-03-02 (Review Session — Phase 3)
- Fixed: import resolution bug in python_adapter.py (two bugs: level off-by-one in relative imports, src/ layout not considered in absolute imports)
- Documented: method double-counting in _extract_definitions (non-blocking, tracked in user_feedback.md)
- Created: user_feedback.md, phase_summary.md, updated ua_testing.md with fix record
- Status: Approved. Phase 3 complete.

### 2026-03-02 (Build Session — Phase 3)
- Completed: Phase 3 build — static analysis pipeline infrastructure
- Created: 9 new modules in analysis/ package
  - models.py: 10 dataclasses for pipeline data structures
  - adapters/protocol.py: LanguageAdapter protocol, AdapterRegistry
  - adapters/python_adapter.py: Python ast-based adapter
  - discovery.py: git ls-files integration, file hashing
  - graph/import_graph.py: import graph with centrality
  - graph/clustering.py: label propagation module detection
  - testing.py: test file detection, coverage.xml parsing
  - scoring.py: file priority scoring
  - orchestrator.py: analyze_repository() entry point
- Verified: All ruff/mypy checks pass on analysis package
- Verified: End-to-end analysis works on this repository
- Artifacts: ua_testing.md created with manual testing steps
- Next: User review of Phase 3, then `/plan:phase 4` for tree-sitter adapters

### 2026-03-02 (Review Session — Phase 2)
- Reviewed: All models, schema, connection layer, and 5 repositories
- Fixed: create() methods now return fully-populated models (id + timestamps)
- Documented: create_many() matching fragility logged in decisions.md for Phase 5
- Status: Approved by user. Phase 2 complete.

### 2026-03-02 (Build Session — Phase 2)
- Completed: Phase 2 build — Pydantic models, SQLite schema, repository layer
- Created: 10 model classes, 11 tables, 5 repositories with full CRUD
- Verified: JSON round-trip for category_relevance, all ruff/mypy checks pass
- Verified: Integration test with all repositories working end-to-end
- Artifacts: ua_testing.md created with manual testing steps
- Next: User review of Phase 2, then `/plan:phase 3` to plan static analysis

### 2026-03-02 (Planning Session — Phase 2)
- Completed: Phase 2 plan — Pydantic models, SQLite schema, repository layer (10 tasks)
- Interface contracts written for all models, connection layer, and 5 repository classes
- Property-based testing candidates identified for Phase 5
- Next: Review plan, then `/plan:build` to execute

### 2026-03-02 (Build Session)
- Completed: Phase 1 build — package structure, config system, CLI commands
- Fixed: Linting issues (line length, type annotations, exception chaining)
- Fixed: Mypy issues (StrEnum backport return type, unused ignore comment)
- All checks pass: ruff, mypy, manual CLI testing
- Artifacts: ua_testing.md, phase_summary.md created
- Next: User review of Phase 1, then `/plan:phase 2` to plan data layer

### 2026-03-02 (Planning Session)
- Completed: Project initialization — created roadmap (14 phases), state tracking, decisions log, and Phase 1 plan
- Decisions: 14-phase breakdown to keep each phase reviewable. Test phases batched. Data layer tests included in Phase 5 batch
- Next: Review Phase 1 plan, then run `/plan:build` to execute

## Blockers
None
