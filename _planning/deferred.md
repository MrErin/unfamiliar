# Deferred Notes

Items flagged for a future phase. Check at the start of each planning phase. Remove entries once addressed.

## Resolved

- [x] **chmod on app-created files** *(noted in Phase 8, resolved 2026-03-11)*: Decision — remove all `chmod` calls from the codebase. Remove config-file API key support. API keys resolved from environment variables only. Security scanning (`secrets.py`) remains unchanged — it reports secret locations without capturing values. See `phases/8-tests-phases-6-7/phase-fixes.md` Fix 1 for implementation details.

- [x] **Reduce retry delays for testing script** *(noted 2026-03-14, resolved 2026-03-17)*: GLM base delay reduced from 30s to 2s in `factory.py` ProviderConfig. GLM uses concurrency-based rate limiting, not RPM/TPM, so sequential calls don't need long backoff. Also removed the 8,000 max_token_budget cap (was free-tier constraint; user has paid account). Added model-family-aware `_get_default_max_tokens()`: Flash→4095, standard→4096.

## Open

- **Static testing mission data for UI iteration** *(noted 2026-03-13)*: Before TUI phases (14-15 at the time of writing), generate a set of static mission data in the finalized JSON format. This allows UI iteration without constantly hitting the LLM. Should be realistic data with 5-7 categories, multiple mission chains, varied difficulties. Store in `_planning/fixtures/` or similar. Surface this when planning Phase 14.

- **GLM read timeout investigation** *(noted 2026-03-14, deferred from Phase 10)*: GLM API (`glm-4.7-Flash`) has intermittent read timeouts that cause mission generation to fail for some categories. Key findings:
  - **Not rate limits** — GLM returns HTTP 429 for rate limits; timeouts are different
  - **Intermittent** — same category can fail 4 consecutive runs then succeed on 5th
  - **External issue** — pipeline code is correct; problem is GLM server-side reliability
  - **Update 2026-03-17:** Retry base delay reduced to 2s; most recent test run failure was a genuine HTTP 429 (rate limit) at briefing generation, not a read timeout. The 60s cooldown in the testing script between briefing→missions may need tuning.

  **Investigation options for future phase:**
  1. Add response time logging per category to identify patterns
  2. Create fresh HTTP client per category (check if ChatZhipuAI shares connection state)
  3. Test with longer cooldowns in testing script (briefing call may exhaust rate limit before missions)
  4. Log context sizes to see if token count correlates with timeouts

- Note: documentation on GLM timeout investigation, including output files from multiple test runs, got moved to `_planning/phases/10`

- **Campaign overwrite confirmation in TUI** *(noted 2026-03-18)*: `create_campaign` currently silently deletes and recreates any existing campaign for the same repo (overwrite semantics). When the TUI is implemented, prompt the user for confirmation before overwriting an ACTIVE campaign that has progress (completed missions, etc.). INITIALIZING campaigns can still be silently overwritten.

- **Themed language in TUI prompts** *(noted 2026-03-18, defer to polish)*: Welcome messages in `on_mount` and error messages throughout `app.py` use canonical command names ("next", "complete", "status"). These should use the active theme's aliases (e.g., "investigate" in Film Noir). `app.py` has `self.router.theme.aliases` available. The `show_missions` hint text in `content.py` also hardcodes "next" and "mission". Requires threading theme aliases into content view methods or passing alias strings at render time.

- **Command reference panel shows canonical names** *(noted 2026-03-18, defer to polish)*: The right-side command reference (`CommandReference` widget) currently shows canonical command names. The user wants it to show themed aliases with short descriptions. Full canonical reference should move to the `help` command output (man-page style). See `tui/widgets/command_ref.py` and `CommandRouter.get_commands()`.

- **Show IN_PROGRESS missions in the `next` list** *(noted 2026-03-18, defer to polish)*: When the user types `next` (or themed alias) to see available leads, only AVAILABLE-status missions are shown. Missions already IN_PROGRESS should also appear in the list, visually marked as active (e.g., `[→]` or `[active]` prefix). Requires `load_available_missions` in `queries.py` to also fetch IN_PROGRESS missions, and `show_missions` in `content.py` to render the status distinction.

- **Mission count discrepancy — investigate unlock notifications** *(noted 2026-03-18)*: During UA testing: started with 17 available, completed 1 (count stayed 17 — likely 1 unlocked but no toast appeared), completed another (count dropped to 13). Expected: count should decrease by 1 per completion, increase by unlocked count. The unlock notification fires only if `result.unlocked_ids` is non-empty. Investigate whether `_unlock_eligible_dependents` is returning empty lists unexpectedly, and whether the count drop of 4 on the second completion is due to missions being IN_PROGRESS from earlier testing (IN_PROGRESS is excluded from the available list). Add logging or a debug command to surface mission status breakdown.
