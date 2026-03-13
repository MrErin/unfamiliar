# Project Roadmap

## Project: Unfamiliar

Requirements: `_planning/requirements.md`
Created: 2026-03-02

## Phases

- [x] Phase 1: Project setup and configuration
- [x] Phase 2: Data layer — schema and models
- [x] Phase 3: Static analysis — core infrastructure and Python adapter
- [x] Phase 4: Static analysis — TypeScript/JavaScript adapters and security
- [x] Phase 5: Tests for phases 2–4 (data layer and static analysis)
- [x] Phase 5.5: Technical debt & test gaps — quick reset
- [x] Phase 6: LLM integration — provider abstraction and briefing generation
- [x] Phase 7: LLM integration — mission generation, validation, and checkpointing
- [x] Phase 8: Tests for phases 6-7 (LLM pipeline)
- [x] Phase 8.5: Phase 8 fixes — chmod removal, mock fixes, cleanup
- [x] Phase 9: Analysis filtering — reduce non-code files at discovery phase *(inserted 2026-03-13)*
- [ ] Phase 10: Campaign orchestration and CLI commands
- [ ] Phase 11: TUI — layout, widgets, and command routing
- [ ] Phase 12: TUI — screens and interaction flows
- [ ] Phase 13: Film Noir theme and narrative
- [ ] Phase 14: Tests for phases 9–13 (filtering, campaign, CLI, TUI, theme)
- [ ] Phase 15: Polish — error handling, accessibility, and edge cases

## Notes

### Phase rationale

This project has significant breadth — static analysis across three languages, an LLM orchestration pipeline, a full TUI application, and a theming system. The 14-phase breakdown keeps each phase reviewable in 10–20 minutes.

**Key structural decisions:**

- **Test phases are batched** — phases 5, 8, and 13 each cover multiple implementation phases. This follows the iterative-build rule: test phases run in new sessions to ensure tests are written from interface contracts, not implementation memory.
- **Setup and data layer skip dedicated test phases** (per iterative-build rules), but data layer tests are included in the Phase 5 batch since the repository layer is non-trivial.
- **Static analysis is split in two** — Phase 3 builds the core framework and Python adapter (the reference implementation). Phase 4 adds TS/JS via Tree-sitter and security tooling. This keeps each phase focused.
- **LLM integration is split in two** — Phase 6 handles provider abstraction and briefing (simpler pipeline). Phase 7 handles mission generation with its complex validation, prerequisite system, and LangGraph checkpointing.
- **TUI is split in three** — layout/widgets (Phase 10), screens/interactions (Phase 11), and theming (Phase 12). The theme is a separate configuration package per the requirements architecture.
- **Phase 14 (polish)** ensures accessibility, error handling, and presentation separation are verified end-to-end, not treated as afterthoughts within earlier phases.

### Dependency chain

```
Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5 (tests)
                                              ↓
                                         Phase 5.5 (debt + test gaps)
                                              ↓
Phase 6 → Phase 7 → Phase 8 (tests)
                         ↓
                    Phase 8.5 (fixes)
                         ↓
                    Phase 9 (filtering) → Phase 10 → Phase 11 → Phase 12 → Phase 13 → Phase 14 (tests)
                                                                                              ↓
                                                                                         Phase 15
```

### Phase 9 insertion (2026-03-13)

Analysis filtering inserted before campaign orchestration. The pipeline was processing too many non-code files (81 of 135 in test repo), causing token bloat and 429 errors. All subsequent phases renumbered +1.
