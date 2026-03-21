"""Theme packages — TCSS stylesheets, vocabulary, command aliases, narrative tone.

A theme is a configuration package with:
- TCSS stylesheet (colors, borders, text styles)
- Command aliases (themed names for canonical commands)
- Vocabulary (what to call missions, chains, etc.)
- Narrative tone (instructions for LLM prompt injection)

v1 ships with Film Noir as the default and only theme.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class NarrativeConfig:
    """Theme-specific narrative instructions for LLM prompt injection.

    Attributes:
        tone: General tone/genre description (e.g., "Film Noir detective").
        title_examples: 3-5 example themed mission titles.
        intro_style: How to write narrative_intro fields.
        outro_style: How to write narrative_outro fields.
    """

    tone: str
    title_examples: list[str]
    intro_style: str
    outro_style: str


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
        narrative: Narrative configuration for LLM prompt injection.
        colors: Mapping from semantic color name to hex code.
            e.g., {"accent": "#c9a227", "text": "#e8e4d9"}
        decorations: Mapping from decoration name to character/string.
            e.g., {"divider": "━━━✦━━━", "bullet": "•"}
        icons: Mapping from status name to icon character.
            e.g., {"available": "○", "completed": "●", "locked": "🔒"}
    """

    name: str
    display_name: str
    css_path: Path
    aliases: dict[str, str]
    vocabulary: dict[str, str]
    narrative: NarrativeConfig
    colors: dict[str, str]
    decorations: dict[str, str]
    icons: dict[str, str]

    def decoration(self, key: str) -> str:
        """Get a decoration string by key, with fallback to key itself.

        Args:
            key: Decoration name (e.g., "divider", "bullet").

        Returns:
            Decoration string if found, otherwise the key unchanged.
        """
        return self.decorations.get(key, key)

    def icon(self, key: str) -> str:
        """Get an icon character by key, with fallback to key itself.

        Args:
            key: Icon name (e.g., "available", "completed", "locked").

        Returns:
            Icon character if found, otherwise the key unchanged.
        """
        return self.icons.get(key, key)

    def vocab(self, key: str) -> str:
        """Get themed vocabulary term, fallback to key itself.

        Args:
            key: Canonical term to look up.

        Returns:
            Themed term if found, otherwise the key unchanged.
        """
        return self.vocabulary.get(key, key)

    def alias(self, key: str) -> str:
        """Get themed command alias, fallback to key itself.

        Args:
            key: Canonical command name to look up.

        Returns:
            Themed alias if found, otherwise the key unchanged.
        """
        return self.aliases.get(key, key)

    def color(self, key: str) -> str:
        """Get a color by semantic key, with fallback to key itself.

        Args:
            key: Semantic color name (e.g., "accent", "text", "error").

        Returns:
            Hex color code if found, otherwise the key unchanged.
            This allows raw hex as fallback.
        """
        return self.colors.get(key, key)


# Registry of available themes
# Intentionally mutable: themes register themselves on import via register_theme()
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
# Deferred import to avoid circular dependency: film_noir/theme.py imports ThemeConfig
# from this module, so we must register after ThemeConfig is fully defined.
from unfamiliar.tui.themes.film_noir.theme import FILM_NOIR_THEME  # noqa: E402

register_theme(FILM_NOIR_THEME)

__all__ = [
    "NarrativeConfig",
    "ThemeConfig",
    "get_theme",
    "list_themes",
    "register_theme",
]
