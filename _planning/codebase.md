# Codebase Overview

Generated: 2026-03-02 (after Phase 2)

## Stack

- **Language:** Python 3.10+
- **CLI Framework:** Typer
- **TUI Framework:** Textual
- **Database:** SQLite (via repository layer)
- **LLM Integration:** LangChain + LangGraph
- **Parsing:** Tree-sitter (multi-language AST)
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
│   │   ├── adapters/        # Language-specific AST adapters
│   │   ├── graph/           # Import graph, module clustering
│   │   └── security/        # Secret detection, CVE scanning
│   ├── llm/                 # LLM integration
│   │   ├── providers/       # Provider abstraction (Anthropic, GLM)
│   │   ├── briefing/        # Codebase briefing generation
│   │   └── missions/        # Mission generation and validation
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
- langchain-core, langchain-anthropic, langgraph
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
