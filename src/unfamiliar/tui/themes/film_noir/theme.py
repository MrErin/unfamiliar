"""Film Noir theme configuration.

The default (and only) theme for v1. Features:
- Dark background with muted golds/ambers for accents
- High contrast text (cream on dark)
- Themed command aliases (detective vocabulary)
- Film noir vocabulary for game terms
"""

from pathlib import Path

from unfamiliar.tui.themes import NarrativeConfig, ThemeConfig

# Path to the TCSS stylesheet (same directory as this file)
_THEME_DIR = Path(__file__).parent

# Command aliases: canonical -> themed
# From requirements §7 command table
_COMMAND_ALIASES: dict[str, str] = {
    "next": "investigate",
    "complete": "file report",
    "status": "case board",
    "briefing": "case file",
    "mission": "lead",
    "notebook": "case notes",
    "unlock": "break in",
    "help": "call in a marker",
    "quit": "bury the day",
    "end campaign": "close the case",
}

# Vocabulary: canonical term -> themed term
# From requirements §7 theme architecture
_VOCABULARY: dict[str, str] = {
    "mission": "lead",
    "missions": "leads",
    "chain": "case thread",
    "chains": "case threads",
    "campaign": "case",
    "campaigns": "cases",
    "category": "precinct",
    "categories": "precincts",
    "complete": "close",
    "completed": "closed",
    "available": "open",
    "locked": "sealed",
    "in_progress": "active",
    "prerequisite": "lead-up",
    "prerequisites": "lead-ups",
    "file_ref": "evidence",
    "file_refs": "evidence",
}

# Narrative configuration for LLM prompt injection
_NARRATIVE = NarrativeConfig(
    tone=(
        "Film Noir detective investigation. Moody, atmospheric, hardboiled. "
        "The developer is a detective investigating an unfamiliar codebase."
    ),
    title_examples=[
        "The Password Vault",
        "Shadows in the Login Flow",
        "Following the Data Trail",
        "The Dead Drop in the Config",
        "Stakeout on the Event Loop",
    ],
    intro_style=(
        "Set a moody, investigative tone. The detective discovers a new lead, "
        "finds a clue, or gets a tip from an informant."
    ),
    outro_style=(
        "Provide closure like a case being solved. The detective pieces together "
        "what they've learned, connecting it to the bigger picture."
    ),
)

FILM_NOIR_THEME = ThemeConfig(
    name="film_noir",
    display_name="Film Noir",
    css_path=_THEME_DIR / "noir.tcss",
    aliases=_COMMAND_ALIASES,
    vocabulary=_VOCABULARY,
    narrative=_NARRATIVE,
)

__all__ = ["FILM_NOIR_THEME"]
