# Decisions Log

## 2026-03-02 — Phase structure and test batching
**Context:** Determining how to break a complex project (static analysis + LLM pipeline + TUI + theming) into reviewable phases.
**Decision:** 14 phases with 3 batched test phases (5, 8, 13). Data layer tests included in Phase 5 despite being optional per iterative-build rules.
**Rationale:** The repository layer involves multiple junction tables and complex queries — testing it early catches schema issues before the static analysis pipeline depends on it. Batching tests keeps the total phase count manageable while still enforcing context separation (new sessions for test phases).

## 2026-03-02 — create_many() id retrieval relies on uniqueness assumption (Phase 5 test note)
**Context:** After bulk insert via `executemany()`, SQLite's `lastrowid` only returns the last inserted id. To return all entities with ids, `ModuleRepository.create_many()`, `MissionRepository.create_many()`, and `ChainRepository.create_many()` each re-fetch all entities for the campaign and match by a unique-ish field (`path`, `title_plain`, `name_plain` respectively).
**Risk:** If two entities in the same campaign share the same match field (e.g., two modules with the same path), the id assignment silently returns wrong results. There are no DB UNIQUE constraints on those fields in those tables.
**Phase 5 action:** Test `create_many()` with duplicate match-field values to confirm and document the failure mode. Consider whether a UNIQUE constraint should be added to `module.path` within a campaign (likely yes), or whether the application layer guarantee is sufficient.

## 2026-03-02 — Source layout: src/ directory
**Context:** Python package structure for a pip-installable CLI tool.
**Decision:** Use `src/unfamiliar/` layout with pyproject.toml.
**Rationale:** The src layout prevents accidental imports from the working directory during development. It's the standard for pip-installable packages and what the requirements describe (`pip install unfamiliar`).

## 2026-03-05 — Category hints rely on naming conventions (document for README)
**Context:** The `_infer_category_hints()` function in `clustering.py` detects investigation categories by matching file paths against keyword patterns (e.g., `test_` → TESTING, `auth` → DOMAIN_BUSINESS_LOGIC). This is a heuristic, not a guarantee.
**Assumptions made:**
- Tests follow naming conventions (`test_`, `_test.py`, `tests/`, `spec/`)
- Business logic files have descriptive names (`service`, `handler`, `processor`)
- Security-relevant code mentions auth/token/credential in filenames
- Entry points are named conventionally (`main.py`, `app.py`, `server.py`)
- Configuration files are named conventionally (`config`, `settings`, `constants`)
**What slips through cracks:**
- Tests in unconventional directories (e.g., `src/checks/`) → no TESTING hint
- Generic filenames like `utils.py`, `helpers.py` → no category hints
- False positives: `todo_list.py` triggers TECHNICAL_DEBT because "todo" is in the name
**Action for v1.0 README:**
- Add "Limitations & Assumptions" section documenting that category hints are convention-based
- Note that unconventional project structures will receive weaker or no hints
- This is acceptable for MVP — hints are suggestions to the LLM, not definitive classifications

## 2026-03-05 — Mutmut configuration and Hypothesis compatibility issue
**Context:** Running mutation testing with `mutmut` to identify test coverage gaps. Encountered `RuntimeError: context has already been set` when mutmut runs tests that involve Hypothesis property-based tests.

**Issue:** Mutmut and Hypothesis both use Python's `contextvars` internally. When mutmut runs tests in isolation, this causes a conflict. Tests pass under normal `pytest` but fail under `mutmut run`.

**Workaround for now:**
- Accept that mutation testing on files with Hypothesis tests will fail
- Focus mutation testing on files without property-based tests
- String mutations in `scoring.py` (e.g., `"test file"` → `"XXtest fileXX"`) are acknowledged as low-value noise

**How to ignore specific mutations (when mutmut works):**
```python
# Add pragma comment to prevent mutation of a line
reasons.append("test file")  # pragma: no mutate
```

**How to run mutmut on specific files:**
```bash
# Pass filename directly as positional argument (not a flag)
.venv/bin/python -m mutmut run "src/unfamiliar/analysis/scoring.py"

# Or use wildcard pattern
.venv/bin/python -m mutmut run "scoring*"
```

**Configuration in pyproject.toml:**
```toml
[tool.mutmut]
paths_to_mutate = ["src/unfamiliar/analysis/scoring.py"]
tests_dir = ["tests/"]
```

**Exclude files from mutation in setup.cfg:**
```ini
[mutmut]
do_not_mutate=
    *__tests.py
```

**Action for later:**
- Investigate mutmut + Hypothesis version compatibility
- Consider isolating Hypothesis tests in separate files that mutmut can skip
- Revisit after major test suite changes

---

## 2026-03-04 — Security scanning perception risk (flagged for v1.0 release)
**Context:** The app includes secret detection (`detect-secrets`) and CVE scanning (`pip-audit`/`npm audit`) as part of static analysis. This is a defensive feature to help users find exposed credentials in their own codebases.
**Risk:** For a free open-source tool, "this tool scans for secrets" can sound suspicious. Users may worry about API key harvesting even though all analysis runs locally and nothing is transmitted.
**Action needed before public release:**
- Add clear documentation that all analysis is local-only
- Consider making security scanning opt-in or adding `--skip-security` flag
- Add a note in README explicitly stating no data leaves the user's machine
**Phase to address:** v1.0 polish/release phase (after MVP complete)
