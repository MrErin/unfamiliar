# Deferred Notes

Items flagged for a future phase. Check at the start of each planning phase. Remove entries once addressed.

## Resolved

- [x] **chmod on app-created files** *(noted in Phase 8, resolved 2026-03-11)*: Decision — remove all `chmod` calls from the codebase. Remove config-file API key support. API keys resolved from environment variables only. Security scanning (`secrets.py`) remains unchanged — it reports secret locations without capturing values. See `phases/8-tests-phases-6-7/phase-fixes.md` Fix 1 for implementation details.

## Open

- **Static testing mission data for UI iteration** *(noted 2026-03-13)*: Before TUI phases (14-15 at the time of writing), generate a set of static mission data in the finalized JSON format. This allows UI iteration without constantly hitting the LLM. Should be realistic data with 5-7 categories, multiple mission chains, varied difficulties. Store in `_planning/fixtures/` or similar. Surface this when planning Phase 14.
