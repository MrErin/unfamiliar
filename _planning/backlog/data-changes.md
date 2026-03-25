# 📊 Data Changes

Content updates, seed data modifications, and dataset tasks.

| Status | Meaning |
|--------|---------|
| `open` | Not yet planned |
| `planned` | Pulled into an active feature |
| `shipped` | Applied and deployed |
| `wont-fix` | Intentionally declined |

---

### D-001 — Improve toast notification phrasing for "cancel quit"
**Status:** open
**Skill/Area:** Theme / Narrative

When user cancels a quit action, the toast currently says "stay" which isn't thematic. Need better Film Noir phrasing (e.g., "back on the case", "not done yet").

---

### D-002 — README documentation for compatibility and limitations
**Status:** open
**Skill/Area:** Documentation

Add to README:
- Which LLM providers are compatible (currently only OpenAI?)
- Which languages have adapters
- Other known limitations
- API key environment variable naming (once F-010 is resolved)

---

### D-003 — Document security scanning clearly for public release
**Status:** open
**Skill/Area:** Documentation
**Source:** review_guide.md Section 5

The app includes secret detection and CVE scanning as defensive analysis features. All analysis is local-only — no data leaves the user's machine. This should be documented clearly before public release to avoid "why is this tool scanning for secrets?" concerns.

**Suggested locations:**
- README section on privacy/security
- First-run message or welcome screen
- `--help` output for `investigate` command

---

### D-004 — Rename canonical command "next" to "list"
**Status:** open
**Skill/Area:** Commands / Theme

Change the canonical command "next" to "list". Also need to initiate a full review of canonical commands and solidify them, especially before introducing more robust theming.

---

### D-005 — Add .rst files to filter exclusions
**Status:** open
**Skill/Area:** Analysis / File filtering

Add .rst files to the filter — they're documentation files, not code. Also consider what other extensions should be automatically excluded.
