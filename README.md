# Unfamiliar

AI-powered codebase onboarding tool that generates structured, gamified missions to guide developers through understanding unfamiliar codebases.

## Overview

Unfamiliar analyzes code across seven investigation categories—architecture, dependencies, data flow, business logic, testing, security, and DevOps—then produces a themed campaign of time-boxed tasks progressing from orientation through exploration to mastery.

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd unfamiliar

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate

# Install in development mode
pip install -e ".[dev]"
```

## Usage

```bash
# Analyze a codebase and generate an investigation campaign
unfamiliar initialize /path/to/repo

# List all saved campaigns
unfamiliar campaigns

# Resume the most recent incomplete campaign
unfamiliar resume

# View all commands
unfamiliar --help
```

## Tech Stack

- **Python 3.10+** — Type-annotated, modern Python
- **LangChain / LangGraph** — LLM integration and agent pipelines
- **Textual** — Terminal UI framework
- **Typer** — CLI framework
- **Tree-sitter** — Multi-language code parsing
- **Pydantic** — Data validation and settings
- **SQLite** — Local storage for campaigns and progress

## License

MIT
