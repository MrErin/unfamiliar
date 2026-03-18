"""Theme packages — TCSS stylesheets, vocabulary, command aliases, narrative tone.

A theme is a configuration package with:
- TCSS stylesheet (colors, borders, text styles)
- Command aliases (themed names for canonical commands)
- Vocabulary (what to call missions, chains, etc.)
- Narrative tone (modifier for LLM text — already generated, just display)

v1 ships with Film Noir as the default and only theme.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class ThemeConfig:
    """Configuration for a TUI theme.

    Attributes:
        name: Theme identifier (e.g., "film_noir").
        display_name: Human-readable name (e.g., "Film Noir").
        css_path: Path to the TCSS stylesheet file.
        aliases: Mapping from canonical command name to themed alias.
            e.g., {"next": "investigate", "complete": "file report"}
        vocabulary: Mapping from canonical term to themed term.
            e.g., {"mission": "lead", "chain": "case thread"}
    """

    name: str
    display_name: str
    css_path: Path
    aliases: dict[str, str]
    vocabulary: dict[str, str]


# Registry of available themes
_THEMES: dict[str, ThemeConfig] = {}


def register_theme(theme: ThemeConfig) -> None:
    """Register a theme configuration.

    Args:
        theme: The theme configuration to register.
    """
    _THEMES[theme.name] = theme


def get_theme(name: str) -> ThemeConfig:
    """Load a theme configuration by name.

    Args:
        name: The theme identifier (e.g., "film_noir").

    Returns:
        The ThemeConfig for the requested theme.

    Raises:
        ValueError: If the theme name is not found.
    """
    if name not in _THEMES:
        available = ", ".join(sorted(_THEMES.keys())) or "none"
        raise ValueError(f"Unknown theme: '{name}'. Available: {available}")
    return _THEMES[name]


def list_themes() -> list[str]:
    """List all registered theme names.

    Returns:
        List of theme identifiers.
    """
    return sorted(_THEMES.keys())


# Import and register the Film Noir theme
from unfamiliar.tui.themes.film_noir.theme import FILM_NOIR_THEME  # noqa: E402

register_theme(FILM_NOIR_THEME)

__all__ = [
    "ThemeConfig",
    "get_theme",
    "list_themes",
    "register_theme",
]
