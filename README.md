# Unfamiliar

[![PyPI version](https://img.shields.io/pypi/v/unfamiliar.svg)](https://pypi.org/project/unfamiliar/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**You've been dropped into an unfamiliar codebase. No onboarding. No guide. Just a wall of files.**

Unfamiliar analyzes a codebase and generates a *campaign* — a series of time-boxed investigation missions that guide you
from confused to capable, one lead at a time. It's structured onboarding for developers who learn by doing, designed for
the way attention actually works.

<!-- TODO: Add a terminal recording or screenshot here. vhs (https://github.com/charmbracelet/vhs) works well for this. -->

---

## What it does

Unfamiliar runs static analysis across your codebase, then uses an LLM to generate a set of **investigation missions**
organized into seven categories:

| Category                | What you investigate                                   |
|-------------------------|--------------------------------------------------------|
| Architecture            | Module structure, entry points, how components connect |
| Domain & Business Logic | Core workflows, rules, failure modes                   |
| Data Flow               | Schema, state management, how data moves               |
| Dependencies            | External services, APIs, key libraries, configuration  |
| Conventions             | Patterns, idioms, error handling style, naming         |
| Testing                 | Coverage, test quality, untested paths                 |
| Technical Debt          | Code smells, structural risks, violations              |

Missions are chained — completing one unlocks the next. You start with a small set of entry points and progressively
unlock the full picture. Each mission tells you exactly what to look at and what question to answer. You investigate in
your own editor; Unfamiliar directs, it doesn't display code.

The default theme is **Film Noir**. Your codebase is a case. Your missions are leads. The terminal is the precinct.

---

## Requirements

- Python 3.11 or later
- A **git repository** to investigate (Unfamiliar requires `.git` to be present)
- An API key for a supported LLM provider:
    - **Anthropic** (default) — Claude models via [console.anthropic.com](https://console.anthropic.com)
    - **Zhipu GLM** — GLM models via [open.bigmodel.cn](https://open.bigmodel.cn)

---

## Installation

```bash
pip install unfamiliar
```

Or in a virtual environment (recommended):

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install unfamiliar
```

---

## Quick start

**1. Set your API key**

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

**2. Start an investigation**

```bash
unfamiliar investigate /path/to/some/repo
```

Unfamiliar analyzes the codebase, generates your missions, and opens the investigation terminal.

**3. Work your leads**

Inside the terminal, type commands to navigate your case:

```
investigate          — show available leads (missions)
investigate 3        — start lead #3
file report          — mark the current lead complete
case board           — campaign overview and progress
case file            — re-read the codebase briefing
bury the day         — end session (progress is saved)
```

Type `call in a marker` to see the full command reference.

---

## Configuration

On first run, Unfamiliar creates `~/.unfamiliar/config.toml` with sensible defaults:

```toml
[general]
provider = "anthropic"   # "anthropic" or "glm"
token_budget = 50000     # LLM token budget for analysis
theme = "film_noir"
```

API keys are **never** stored in the config file. Set them as environment variables:

| Provider              | Environment variable | Notes                      |
|-----------------------|----------------------|----------------------------|
| `anthropic` (default) | `ANTHROPIC_API_KEY`  |                            |
| `glm`                 | `ZHIPUAI_API_KEY`    | OpenAI-compatible endpoint |
| Any provider          | `UNFAMILIAR_API_KEY` | Generic fallback           |

**To use Zhipu GLM:**

```toml
[general]
provider = "glm"
```

```bash
export ZHIPUAI_API_KEY=your-key
```

**Advanced: override provider defaults**

```toml
[llm]
model = "claude-opus-4"       # override default model
max_tokens = 8192              # override max output tokens
base_url = "https://..."       # custom OpenAI-compatible endpoint
api_key_env = "MY_KEY"         # read API key from a custom env var
```

You can also override model and token limit per-session via environment variables:

```bash
UNFAMILIAR_MODEL=claude-haiku-4-5 unfamiliar investigate /path/to/repo
UNFAMILIAR_MAX_TOKENS=2048 unfamiliar investigate /path/to/repo
```

---

## All CLI commands

```
unfamiliar investigate <repo>   Start or resume an investigation for a repo
unfamiliar campaigns            List all saved campaigns
unfamiliar resume               Resume the most recent active campaign
unfamiliar --version            Show version
```

---

## All TUI commands

Commands inside the investigation terminal (Film Noir theme):

| Command            | What it does                         |
|--------------------|--------------------------------------|
| `investigate`      | Show available leads                 |
| `investigate <N>`  | Start lead number N                  |
| `lead <N>`         | Show details for lead N              |
| `file report`      | Mark current lead complete           |
| `case board`       | Campaign overview and progress       |
| `case file`        | Re-read the codebase briefing        |
| `break in <N>`     | Force-unlock a sealed lead by number |
| `call in a marker` | Show all commands                    |
| `bury the day`     | End session (progress saved)         |
| `close the case`   | End the campaign with a final report |

---

## Campaign storage

Campaigns are stored locally at `~/.unfamiliar/campaigns/`. Each repo gets its own subdirectory. Nothing is sent
anywhere except to your configured LLM provider during analysis.

---

## Support

If Unfamiliar is useful to you, consider leaving a tip:

[![Support on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/PLACEHOLDER)

---

## License

MIT — see [LICENSE](LICENSE) for details.
