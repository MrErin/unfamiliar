# Deferred Notes

Items flagged for a future phase. Check at the start of each planning phase. Remove entries once addressed.

## Resolved

- [x] **chmod on app-created files** *(noted in Phase 8, resolved 2026-03-11)*: Decision — remove all `chmod` calls from the codebase. Remove config-file API key support. API keys resolved from environment variables only. Security scanning (`secrets.py`) remains unchanged — it reports secret locations without capturing values. See `phases/8-tests-phases-6-7/phase-fixes.md` Fix 1 for implementation details.

## Open

- **Static testing mission data for UI iteration** *(noted 2026-03-13)*: Before TUI phases (14-15 at the time of writing), generate a set of static mission data in the finalized JSON format. This allows UI iteration without constantly hitting the LLM. Should be realistic data with 5-7 categories, multiple mission chains, varied difficulties. Store in `_planning/fixtures/` or similar. Surface this when planning Phase 14.

- **GLM read timeout investigation** *(noted 2026-03-14, deferred from Phase 10)*: GLM API (`glm-4.7-Flash`) has intermittent read timeouts that cause mission generation to fail for some categories. Key findings:
  - **Not rate limits** — GLM returns HTTP 429 for rate limits; timeouts are different
  - **Not fixed by longer retry delays** — GLM already uses 30s base delay (7.5+ min total wait), but same request succeeds 10-60 minutes later
  - **Intermittent** — same category can fail 4 consecutive runs then succeed on 5th
  - **External issue** — pipeline code is correct; problem is GLM server-side reliability
  - **Theories** (from `test_pipeline_issue.md`): GLM server intermittency, connection state corruption, GLM rate limiting via timeout (not 429), request size triggering different processing path

  **Investigation options for future phase:**
  1. Add response time logging per category to identify patterns
  2. Create fresh HTTP client per category (check if ChatZhipuAI shares connection state)
  3. Test with 5-10 minute cooldowns between categories
  4. Log context sizes to see if token count correlates with timeouts

- **Reduce retry delays for testing script** *(user request 2026-03-14)*: Since longer retry delays don't appear to improve success rates (GLM timeouts are external), reduce the base delay for GLM in `llm/retry.py` to make test runs faster. Current: 30s base → 7.5+ min per failed category. Suggested: 10s or 15s base. This is a quality-of-life improvement for development/testing, not production behavior (production may want longer delays).
- Note: documentation on this issue, including output files from multiple test runs, got moved to `_planning/phases/10`
