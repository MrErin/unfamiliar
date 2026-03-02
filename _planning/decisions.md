# Decisions Log

## 2026-03-02 — Phase structure and test batching
**Context:** Determining how to break a complex project (static analysis + LLM pipeline + TUI + theming) into reviewable phases.
**Decision:** 14 phases with 3 batched test phases (5, 8, 13). Data layer tests included in Phase 5 despite being optional per iterative-build rules.
**Rationale:** The repository layer involves multiple junction tables and complex queries — testing it early catches schema issues before the static analysis pipeline depends on it. Batching tests keeps the total phase count manageable while still enforcing context separation (new sessions for test phases).

## 2026-03-02 — Source layout: src/ directory
**Context:** Python package structure for a pip-installable CLI tool.
**Decision:** Use `src/unfamiliar/` layout with pyproject.toml.
**Rationale:** The src layout prevents accidental imports from the working directory during development. It's the standard for pip-installable packages and what the requirements describe (`pip install unfamiliar`).
