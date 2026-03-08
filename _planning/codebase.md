# Codebase Overview

Generated: 2026-03-02 (after Phase 3)

## Stack

- **Language:** Python 3.10+
- **CLI Framework:** Typer
- **TUI Framework:** Textual
- **Database:** SQLite (via repository layer)
- **LLM Integration:** LangChain + LangGraph
- **Parsing:** stdlib ast (Python), Tree-sitter (multi-language, Phase 4)
- **Validation:** Pydantic v2

## Project Structure

```
unfamiliar/
├── pyproject.toml           # Package config, dependencies, tool settings
├── src/unfamiliar/
│   ├── __init__.py          # Package version
│   ├── __main__.py          # python -m unfamiliar entry
│   ├── cli.py               # Typer CLI commands
│   ├── config.py            # Config loading, API keys, campaign dirs
│   ├── constants.py         # Domain enums and defaults
│   ├── models/              # Pydantic domain models
│   │   ├── __init__.py      # Re-exports all models
│   │   ├── campaign.py      # Campaign, Briefing
│   │   ├── mission.py       # Mission, MissionChain, junction models
│   │   └── analysis.py      # Module, FileSnapshot
│   ├── db/                  # SQLite repository layer
│   │   ├── __init__.py      # open_campaign_db entry point
│   │   ├── schema.py        # SCHEMA_SQL, SCHEMA_VERSION
│   │   ├── connection.py    # open_database, init_database
│   │   └── repositories/
│   │       ├── __init__.py  # Re-exports all repos
│   │       ├── campaign.py  # CampaignRepository
│   │       ├── module.py    # ModuleRepository
│   │       ├── mission.py   # MissionRepository
│   │       ├── chain.py     # ChainRepository
│   │       └── file_snapshot.py  # FileSnapshotRepository
│   ├── analysis/            # Static analysis pipeline
│   │   ├── __init__.py      # Re-exports analyze_repository, AnalysisResult
│   │   ├── models.py        # Dataclasses for pipeline data structures
│   │   ├── discovery.py     # File discovery via git ls-files
│   │   ├── orchestrator.py  # analyze_repository() entry point
│   │   ├── scoring.py       # File priority scoring
│   │   ├── testing.py       # Test file detection, coverage parsing
│   │   ├── adapters/        # Language-specific AST adapters
│   │   │   ├── __init__.py  # create_default_registry, PythonAdapter
│   │   │   ├── protocol.py  # LanguageAdapter protocol, AdapterRegistry
│   │   │   └── python_adapter.py  # Python ast-based adapter
│   │   ├── graph/           # Import graph, module clustering
│   │   │   ├── __init__.py  # Re-exports graph functions
│   │   │   ├── import_graph.py  # build_import_graph, get_hub_files
│   │   │   └── clustering.py    # detect_modules via label propagation
│   │   └── security/        # Secret detection, CVE scanning (Phase 4)
│   ├── llm/                 # LLM integration (Phase 6)
│   │   ├── __init__.py      # Public API exports
│   │   ├── exceptions.py    # Exception hierarchy (LLMError, ProviderError, etc.)
│   │   ├── retry.py         # Exponential backoff retry utilities
│   │   ├── context.py       # AnalysisResult → LLM context transformer
│   │   ├── providers/       # Provider abstraction
│   │   │   ├── __init__.py  # create_chat_model export
│   │   │   └── factory.py   # create_chat_model() for Anthropic, GLM
│   │   ├── briefing/        # Codebase briefing generation
│   │   │   ├── __init__.py  # generate_briefing, BriefingResult exports
│   │   │   ├── schemas.py   # BriefingResponse, ModuleDescription
│   │   │   ├── prompts.py   # BRIEFING_PROMPT template
│   │   │   └── generator.py # generate_briefing() orchestrator
│   │   └── missions/        # Mission generation and validation (Phase 7)
│   ├── campaign/            # Campaign lifecycle orchestration
│   ├── tui/                 # Textual TUI application
│   │   ├── screens/         # Screen definitions
│   │   ├── widgets/         # Custom widgets
│   │   └── themes/          # Theme packages
│   │       └── film_noir/   # Film Noir theme (default)
│   └── standards/           # Built-in coding standards
└── tests/                   # Test suite (to be created in Phase 5)
```

## Key Files

| File | Purpose |
|------|---------|
| `cli.py` | Entry point for all CLI commands. Validates config and git repo on entry. |
| `config.py` | Loads `~/.unfamiliar/config.toml`. Resolves API keys with precedence. |
| `constants.py` | All domain enums: InvestigationCategory, MissionStatus, etc. |
| `models/__init__.py` | Re-exports all Pydantic models for convenient importing. |
| `db/__init__.py` | `open_campaign_db()` entry point returns connection + all repos. |
| `db/schema.py` | Complete DDL for 11 tables with indexes. Schema version "1.0". |
| `analysis/__init__.py` | `analyze_repository()`, `AnalysisResult`, `AnalysisError` entry points. |
| `analysis/adapters/__init__.py` | `create_default_registry()`, `PythonAdapter` for parsing. |
| `llm/__init__.py` | `create_chat_model()`, `generate_briefing()`, exceptions for LLM layer. |

## CLI Commands

| Command | Purpose |
|---------|---------|
| `investigate <repo>` | Start or resume an investigation |
| `campaigns` | List all saved campaigns |
| `resume` | Resume most recent active campaign |
| `reconnect <campaign> <path>` | Re-link orphaned campaign |
| `upgrade [campaign]` | Upgrade campaign(s) to current schema |

## Configuration

Location: `~/.unfamiliar/config.toml`

```toml
[general]
provider = "anthropic"
token_budget = 50000
theme = "film_noir"

# [api_keys]  # Only read if file mode is 600
# anthropic = "sk-..."
```

API key resolution order:
1. Provider-specific env var (e.g., `ANTHROPIC_API_KEY`)
2. Generic `UNFAMILIAR_API_KEY` env var
3. Config file `[api_keys]` section (strict permissions only)

## Data Model

Core entities implemented in Phase 2:

### Primary Entities

| Model | Purpose | Key Fields |
|-------|---------|------------|
| `Campaign` | An investigation of a codebase | repo_path, status, theme, mode |
| `Mission` | A single investigation task | title, category, difficulty, status |
| `Module` | A logical code unit | name, path, category_relevance (JSON) |
| `Briefing` | LLM-generated codebase summary | summary, tech_stack (JSON), security_posture |
| `MissionChain` | Ordered learning path through missions | name, category, sort_order |
| `FileSnapshot` | File state at analysis time | file_path, file_hash, last_analyzed |

### Junction Models

| Model | Purpose |
|-------|---------|
| `MissionFileRef` | Links missions to specific files/lines |
| `MissionPrerequisite` | DAG of mission dependencies |
| `ModuleMissionLink` | Many-to-many: modules ↔ missions |
| `ChainMissionLink` | Many-to-many: chains ↔ missions (ordered) |

### Database Schema

- **11 tables:** meta, campaign, briefing, module, mission, mission_file_ref, mission_prerequisite, module_mission, mission_chain, chain_mission, file_snapshot
- **WAL mode** for concurrent reads during TUI sessions
- **Foreign keys** enabled with CASCADE deletes
- **Indexes** on foreign keys and common query patterns (status, category)
- **JSON columns** for list fields (tech_stack, category_relevance)

## Dependencies

### Runtime
- langchain, langchain-core, langchain-anthropic, langchain-community, langgraph
- textual, typer[all]
- pydantic, pydantic-settings
- tree-sitter, detect-secrets, pip-audit

### Development
- pytest, pytest-cov, pytest-asyncio
- hypothesis (property-based testing)
- ruff (linting/formatting)
- mypy (type checking)

## Conventions

- **Line length:** 88 characters (Ruff default)
- **Type hints:** Required on all public functions (mypy strict)
- **Imports:** Sorted by isort (via Ruff)
- **Docstrings:** Module-level for all packages, function-level for public APIs
- **Database:** No ORM — direct sqlite3 with parameterized queries
- **Timestamps:** ISO 8601 text format (SQLite has no native datetime)

## Static Analysis Pipeline (Phase 3)

### Entry Point

```python
from unfamiliar.analysis import analyze_repository, AnalysisResult

result = analyze_repository(Path("/path/to/repo"))
```

### Pipeline Stages

1. **File Discovery** — git ls-files, SHA-256 hashing, language classification
2. **Parsing** — Language adapters extract imports, definitions, entry points
3. **Import Graph** — Build directed graph, compute in-degree centrality
4. **Module Detection** — Label propagation clustering on import graph
5. **Test Detection** — Naming convention matching, coverage.xml parsing
6. **File Scoring** — Priority scoring for LLM token budget allocation

### Analysis Data Structures

| Dataclass | Purpose |
|-----------|---------|
| `FileInfo` | Discovered file metadata (path, language, size, hash) |
| `ParsedFile` | Parse results (imports, definitions, entry points, complexity) |
| `ImportGraph` | Directed import relationships with centrality |
| `DetectedModule` | Clustered module with confidence score |
| `TestInfo` | Test files, source-to-test mapping, coverage |
| `ScoredFile` | File with priority score and reasons |
| `AnalysisResult` | Complete pipeline output for LLM consumption |

### Language Adapters

Adapters implement the `LanguageAdapter` protocol:

- `supported_extensions()` — Returns frozenset of file extensions
- `can_handle(path)` — Checks if adapter handles the file
- `parse_file(path, content)` — Returns ParsedFile with structure
- `resolve_import(source, target, repo_files)` — Maps imports to repo files

**Python Adapter** (Phase 3): Uses stdlib `ast` module for parsing.

### File Scoring

Scoring criteria (additive):

| Signal | Score | Condition |
|--------|-------|-----------|
| Entry point | +100 | File contains entry point (main, CLI, API) |
| High centrality | +50 | in-degree >= 3 (hub file) |
| High complexity | +30 | Cyclomatic complexity >= 15 |
| Test file | +20 | Matches test naming convention |

## LLM Integration Layer (Phase 6)

### Entry Point

```python
from unfamiliar.llm import create_chat_model, generate_briefing, BriefingResult
from unfamiliar.config import load_config

config = load_config()
model = create_chat_model(config)
result = generate_briefing(analysis_result, model)
```

### Provider Factory

`create_chat_model(config)` creates LangChain chat models:
- **Anthropic**: Uses `init_chat_model()` with `claude-sonnet-4-5-20250929`
- **GLM (Zhipu)**: Uses `ChatZhipuAI` from langchain-community with `glm-4`
- Default settings: temperature=0.2, max_tokens=4096, max_retries=2

### Context Builder

`build_briefing_context(analysis, token_budget)` transforms AnalysisResult into LLM-ready text:
- **Repository Overview**: Languages, file count, repo path
- **Entry Points**: Grouped by file with line numbers
- **Module Structure**: Detected clusters with category hints
- **Import Graph**: Hub files and edge counts
- **Test Coverage**: Test files and coverage data
- **Security Findings**: Secrets and vulnerabilities
- **Key File Contents**: High-priority files within token budget

### Briefing Generation

`generate_briefing(analysis, model, token_budget)` produces structured output:
- Single LLM call via `.with_structured_output(BriefingResponse)`
- Retry handling with exponential backoff for transient errors
- Immediate fail on authentication errors

### Exception Hierarchy

```
LLMError (base)
├── ProviderError        — Unknown provider, missing API key
├── AuthenticationError  — 401/403 from provider
├── BriefingGenerationError — Generation failed after retries
└── TokenBudgetExceededError — Context too large (future)
```

### LLM Package Structure

```
llm/
├── __init__.py           # Public API exports
├── exceptions.py         # Exception hierarchy
├── retry.py              # with_llm_retry() exponential backoff
├── context.py            # build_briefing_context()
├── providers/
│   ├── __init__.py       # create_chat_model export
│   └── factory.py        # create_chat_model() implementation
└── briefing/
    ├── __init__.py       # generate_briefing, BriefingResult exports
    ├── schemas.py        # BriefingResponse, ModuleDescription
    ├── prompts.py        # BRIEFING_PROMPT template
    └── generator.py      # generate_briefing() implementation
```

