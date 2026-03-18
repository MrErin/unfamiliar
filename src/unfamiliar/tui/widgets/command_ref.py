"""Command reference widget.

Displays all available commands with their aliases in a compact panel.
Docked to the right side with fixed width.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from rich.text import Text
from textual.containers import VerticalScroll
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Static

if TYPE_CHECKING:
    from textual.app import ComposeResult

    from unfamiliar.tui.views import CommandInfo


class CommandReference(Widget):
    """Widget displaying available commands with themed aliases.

    Shows a list of commands in a compact format, with both
    canonical names and themed aliases. Fixed width, docked right.

    Attributes:
        commands: Reactive list of CommandInfo to display.

    Note: Styling is defined in noir.tcss, not DEFAULT_CSS, to use theme variables.
    """

    commands: reactive[list[CommandInfo]] = reactive([])

    def __init__(
        self,
        commands: list[CommandInfo] | None = None,
        *,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        """Initialize the command reference widget.

        Args:
            commands: Initial list of commands to display.
            name: Widget name.
            id: Widget ID.
            classes: Space-separated CSS classes.
        """
        super().__init__(name=name, id=id, classes=classes)
        self.commands = commands or []

    def compose(self) -> ComposeResult:
        """Compose the command reference layout."""
        yield Static(
            Text("Commands", style="bold #c9a227"),
            classes="command-title",
        )
        yield VerticalScroll(id="command-list")

    def _update_children(self) -> None:
        """Update the command list with current data."""
        list_container = self.query_one("#command-list", VerticalScroll)
        # Remove existing command entries
        list_container.remove_children()

        # Add command entries
        for cmd in self.commands:
            entry = Static(classes="command-entry")
            # Build formatted text: canonical | alias
            text = Text()
            text.append(cmd.canonical, style="#e8e4d9")
            text.append(" | ", style="#5a574d")
            text.append(cmd.alias, style="italic #8a8678")
            entry.update(text)
            list_container.mount(entry)

    def watch_commands(
        self, old_commands: list[CommandInfo], new_commands: list[CommandInfo]
    ) -> None:
        """React to command list changes."""
        self.call_after_refresh(self._update_children)

    def on_mount(self) -> None:
        """Render initial data on mount."""
        # Defer render until children are mounted
        # (parent on_mount fires before children exist)
        self.call_after_refresh(self._update_children)

    def update_commands(self, commands: list[CommandInfo]) -> None:
        """Update the command list.

        Args:
            commands: New list of commands to display.
        """
        self.commands = commands


__all__ = ["CommandReference"]
