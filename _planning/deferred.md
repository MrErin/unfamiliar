# Deferred Notes

Items flagged for a future phase. Check at the start of each planning phase. Remove entries once addressed.

## Resolved

- [x] **chmod on app-created files** *(noted in Phase 8, resolved 2026-03-11)*: Decision — remove all `chmod` calls from the codebase. Remove config-file API key support. API keys resolved from environment variables only. Security scanning (`secrets.py`) remains unchanged — it reports secret locations without capturing values. See `phases/8-tests-phases-6-7/phase-fixes.md` Fix 1 for implementation details.

## Open

(none)
