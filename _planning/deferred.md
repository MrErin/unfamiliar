# Deferred Notes

Items flagged for a future phase. Check at the start of each planning phase. Remove entries once addressed.

## Resolved

- [x] **chmod on app-created files** *(noted in Phase 8, resolved 2026-03-11)*: Decision — remove all `chmod` calls from the codebase. Remove config-file API key support. API keys resolved from environment variables only. Security scanning (`secrets.py`) remains unchanged — it reports secret locations without capturing values. See `phases/8-tests-phases-6-7/phase-fixes.md` Fix 1 for implementation details.

- [x] **Reduce retry delays for testing script** *(noted 2026-03-14, resolved 2026-03-17)*: GLM base delay reduced from 30s to 2s in `factory.py` ProviderConfig. GLM uses concurrency-based rate limiting, not RPM/TPM, so sequential calls don't need long backoff. Also removed the 8,000 max_token_budget cap (was free-tier constraint; user has paid account). Added model-family-aware `_get_default_max_tokens()`: Flash→4095, standard→4096.

- [x] **Command reference panel shows canonical names** *(noted 2026-03-18, resolved 2026-03-19 Phase 18)*: Now shows themed alias + description. Full canonical reference moved to `help` command output (man-page style).

- [x] **Show IN_PROGRESS missions in the `next` list** *(noted 2026-03-18, resolved 2026-03-19 Phase 18)*: Implemented `load_actionable_missions()` which returns IN_PROGRESS + AVAILABLE missions. In-progress missions show `[ACTIVE]` status marker.

## Open

- **Campaign overwrite confirmation in TUI** *(noted 2026-03-18, defer to polish)*: `create_campaign` currently silently deletes and recreates any existing campaign for the same repo (overwrite semantics). Prompt the user for confirmation before overwriting an ACTIVE campaign that has progress. INITIALIZING campaigns can still be silently overwritten.

- **Themed language in TUI prompts** *(noted 2026-03-18, defer to polish)*: Welcome messages in `on_mount` and error messages throughout `app.py` use canonical command names ("next", "complete", "status"). These should use the active theme's aliases (e.g., "investigate" in Film Noir). `app.py` has `self.router.theme.aliases` available. The `show_missions` hint text in `content.py` also hardcodes "next" and "mission". Requires threading theme aliases into content view methods or passing alias strings at render time.

- **Mission count discrepancy — investigate unlock notifications** *(noted 2026-03-18, defer to polish)*: During UA testing: started with 17 available, completed 1 (count stayed 17 — likely 1 unlocked but no toast appeared), completed another (count dropped to 13). The unlock notification fires only if `result.unlocked_ids` is non-empty. Investigate whether `_unlock_eligible_dependents` is returning empty lists unexpectedly. Add logging or a debug command to surface mission status breakdown.

- **Modal keyboard navigation** *(noted 2026-03-19, Phase 18 UA, defer to polish)*: Arrow keys don't move button focus in confirmation modals (e.g., quit confirmation). Tab works, but arrow key support expected.

- **Keyboard shortcut to re-focus command input** *(noted 2026-03-19, Phase 18 UA, defer to polish)*: Once the command input is defocused (Escape), there's no keyboard shortcut to return focus — requires mouse click. Consider a key binding (e.g., `/` or `i`) to refocus.

- **Duplicate thematic mission titles** *(noted 2026-03-19, Phase 18 UA, low priority)*: Two missions with same thematic title "The Testing Grounds" (different `title_plain` values). LLM collision, probabilistic — hard to prevent entirely. Could add post-generation deduplication check or prompt instruction.

- **Spurious campaign directories** *(noted 2026-03-19, Phase 18 UA, investigate)*: Unfamiliar is adding lots of repos to `~/.unfamiliar/campaigns` directory that the user hasn't explicitly added. Investigate what's triggering campaign creation for unintended repos.

- **Command reference header styling** *(noted 2026-03-19, Phase 18 UA, defer to polish)*: "Commands" header in the right panel should be larger or otherwise differentiated from the rest of the commands.

- **Re-open closed case functionality** *(noted 2026-03-19, Phase 18 UA, defer to polish)*: Need a means of re-opening a closed case. `unfamiliar resume` is for picking up the last case, but there's no way to reopen a case that's been closed.

- **Hardcoded TUI strings for theme isolation** *(noted 2026-03-23, defer to theme work)*:
  The following strings should move to `ThemeConfig` for full theme configurability:

  **app.py:**
  - `on_mount` welcome messages (L150-173) — "Welcome back, Detective." and three prompt variants
  - `_close_campaign` summary (L556-563) — "The investigation has concluded." / "Thank you for your service, Detective."
  - `_handle_notebook` placeholder (L437) — "Notebook (v1.1 feature):"
  - `_handle_unlock` error messages (L447-457) — usage examples with command syntax

  **content.py:** Already uses `self.theme.vocab()` and `self.theme.alias()` — no changes needed.

  **Action**: Add `welcome_*`, `close_*`, and `error_*` message templates to `ThemeConfig` or a nested `MessageConfig` class. Pass themed messages from `on_mount` instead of hardcoding.
