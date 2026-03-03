# Codebase Overview

Generated: 2026-03-02 (after Phase 1)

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
│   ├── db/                  # SQLite repository layer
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

## Data Model (Planned)

Core entities to be implemented in Phase 2:

- **Campaign** — An investigation of a codebase
- **Mission** — A single task within a campaign
- **Module** — A discovered code module
- **Briefing** — LLM-generated codebase summary
- **Dependency** — External library/service
- **Finding** — Security or quality issue
