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
