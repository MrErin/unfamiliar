"""Content area widget.

Main scrollable content region for the TUI.
Displays different content types: text, mission lists, mission detail,
status (case board), briefing, completion message.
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

    from unfamiliar.tui.themes import ThemeConfig
    from unfamiliar.tui.views import (
        BriefingData,
        CommandInfo,
        CompletionData,
        MissionDetail,
        MissionSummary,
        StatusData,
    )


class ContentArea(Widget):
    """Main scrollable content area for the TUI.

    Displays various content types with theme-aware styling.
    Methods to render different views:
    - show_text(markup): Render Rich markup text
    - show_missions(missions): Render mission list
    - show_mission_detail(detail): Render full mission view
    - show_status(data): Render case board
    - show_briefing(data): Render briefing
    - show_completion(data): Render completion message
    - clear(): Clear content

    Attributes:
        content: Reactive text content to display.
        theme: Theme configuration for vocabulary and styling.

    Note: Styling is defined in noir.tcss, not DEFAULT_CSS, to use theme variables.
    """

    content: reactive[str] = reactive("")

    def __init__(
        self,
        theme: ThemeConfig,
        *,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        """Initialize the content area.

        Args:
            theme: Theme configuration for vocabulary and styling.
            name: Widget name.
            id: Widget ID.
            classes: Space-separated CSS classes.
        """
        super().__init__(name=name, id=id, classes=classes)
        self.theme = theme

    def compose(self) -> ComposeResult:
        """Compose the content area layout."""
        yield VerticalScroll(
            Static("", id="content-body"),
            id="content-scroll",
        )

    def _get_body(self) -> Static:
        """Get the content body widget."""
        return self.query_one("#content-body", Static)

    def _clear_and_set(self, text: Text | str) -> None:
        """Clear content and set new text.

        Args:
            text: Text to display (Rich Text or string).
        """
        body = self._get_body()
        body.update(text)

    def show_text(self, markup: str) -> None:
        """Display Rich markup text.

        Args:
            markup: Rich markup string to render.
        """
        self._clear_and_set(Text.from_markup(markup))

    def show_welcome(self, campaign_name: str) -> None:
        """Display welcome/resume message.

        Args:
            campaign_name: Name of the campaign.
        """
        text = Text()
        text.append("Welcome back, Detective.\n\n", style="bold #c9a227")
        text.append("You're continuing: ", style="#8a8678")
        text.append(f"{campaign_name}\n\n", style="#e8e4d9")
        text.append(
            "Type a command to proceed, or use ",
            style="#5a574d",
        )
        text.append("'help'", style="italic #c9a227")
        text.append(
            " to see available commands.\n",
            style="#5a574d",
        )
        self._clear_and_set(text)

    def show_missions(self, missions: list[MissionSummary]) -> None:
        """Display a list of available missions.

        Args:
            missions: List of mission summaries to display.
        """
        # Get themed terms
        mission_term = self.theme.vocab("mission")
        missions_term = self.theme.vocab("missions")
        available_term = self.theme.vocab("available")
        prerequisite_term = self.theme.vocab("prerequisite")

        if not missions:
            text = Text()
            text.append(
                f"No {missions_term} {available_term}.\n\n", style="italic #8a8678"
            )
            text.append(
                f"Complete {prerequisite_term}s to unlock more {missions_term}.",
                style="#5a574d",
            )
            self._clear_and_set(text)
            return

        text = Text()
        # Header uses themed terms: "Available Leads" or "Open Leads"
        text.append(
            f"{available_term.title()} {missions_term.title()}\n",
            style="bold #c9a227",
        )
        text.append("=" * 40 + "\n\n", style="#3d3d45")

        for i, mission in enumerate(missions, 1):
            # Mission number and title
            text.append(f"[{i}] ", style="bold #c9a227")
            text.append(f"{mission.title}\n", style="#e8e4d9")

            # Meta info
            meta_parts = []
            meta_parts.append(mission.category)
            meta_parts.append(f"{mission.difficulty}")
            meta_parts.append(f"{mission.time_minutes} min")
            text.append(f"    {' | '.join(meta_parts)}\n", style="#8a8678")

            # Security tag if present
            if mission.security_tag:
                text.append("    [SECURITY]\n", style="bold #8b6914")

            # Status indicator for in-progress missions
            if mission.status == "in_progress":
                status_term = self.theme.vocab("in_progress")
                text.append(f"    [{status_term.upper()}]\n", style="bold #3a5a8b")

            text.append("\n")

        # Hint text uses themed command aliases
        next_alias = self.theme.alias("next")
        mission_alias = self.theme.alias("mission")
        text.append(
            f"Type '{next_alias} <N>' to start a {mission_term}, "
            f"or '{mission_alias} <N>' to peek.\n",
            style="dim #5a574d",
        )

        self._clear_and_set(text)

    def show_mission_detail(self, detail: MissionDetail) -> None:
        """Display detailed information for a single mission.

        Args:
            detail: Mission detail data to display.
        """
        # Get themed terms
        mission_term = self.theme.vocab("mission")
        file_ref_term = self.theme.vocab("file_ref")
        prereq_term = self.theme.vocab("prerequisite")

        text = Text()

        # Title
        text.append(f"{detail.title}\n", style="bold #c9a227")
        text.append("=" * 60 + "\n\n", style="#3d3d45")

        # Status with themed label
        status_style = {
            "available": "#4a7c4e",
            "locked": "#8b6914",
            "completed": "dim #5a574d",
            "in_progress": "#3a5a8b",
        }.get(detail.status, "#8a8678")

        # Get themed status term
        status_term = self.theme.vocab(detail.status)
        text.append("Status: ", style="#8a8678")
        text.append(f"{status_term.replace('_', ' ').title()}\n", style=status_style)

        # Category and difficulty
        text.append(
            f"Category: {detail.category} | Difficulty: {detail.difficulty} | ",
            style="#8a8678",
        )
        text.append(f"Time: ~{detail.time_minutes} min\n\n", style="#8a8678")

        # Narrative intro
        if detail.narrative_intro:
            text.append(f"{detail.narrative_intro}\n\n", style="italic #8a8678")

        # Description
        text.append("Briefing\n", style="bold #c9a227")
        text.append(f"{detail.description}\n\n", style="#e8e4d9")

        # Completion condition
        text.append("Completion Condition\n", style="bold #c9a227")
        text.append(f"{detail.completion_condition}\n\n", style="#e8e4d9")

        # File references with themed header
        if detail.file_refs:
            text.append(f"{file_ref_term.title()} Files\n", style="bold #c9a227")
            for ref in detail.file_refs:
                location = ref.file_path
                if ref.line_start is not None:
                    if ref.line_end is not None and ref.line_end != ref.line_start:
                        location += f":{ref.line_start}-{ref.line_end}"
                    else:
                        location += f":{ref.line_start}"
                text.append(f"  • {location}", style="#8a8678")
                if ref.description:
                    text.append(f" — {ref.description}", style="dim #5a574d")
                text.append("\n")
            text.append("\n")

        # Prerequisites with themed header
        if detail.prerequisites:
            text.append(f"{prereq_term.title()}s\n", style="bold #c9a227")
            for prereq in detail.prerequisites:
                text.append(f"  • {prereq}\n", style="#5a574d")
            text.append("\n")

        # Security tag
        if detail.security_tag:
            text.append(
                f"[SECURITY-SENSITIVE] This {mission_term} involves security-relevant code.\n",  # noqa: E501
                style="bold #8b6914",
            )

        self._clear_and_set(text)

    def show_status(self, data: StatusData) -> None:
        """Display the case board (campaign status).

        Args:
            data: Status data to display.
        """
        # Get themed terms
        mission_term = self.theme.vocab("mission")
        missions_term = self.theme.vocab("missions")
        chains_term = self.theme.vocab("chains")
        category_term = self.theme.vocab("category")
        available_term = self.theme.vocab("available")
        in_progress_term = self.theme.vocab("in_progress")
        locked_term = self.theme.vocab("locked")
        completed_term = self.theme.vocab("completed")

        text = Text()

        # Header - themed: "Case Board" stays as-is for Film Noir
        text.append("Case Board\n", style="bold #c9a227")
        text.append("=" * 60 + "\n\n", style="#3d3d45")

        # Overall progress
        text.append(f"{data.campaign_name}\n\n", style="#e8e4d9")
        text.append("Overall Progress: ", style="#8a8678")
        text.append(f"{data.overall_percent}%\n", style="bold #c9a227")
        text.append(
            f"({data.completed}/{data.total} {missions_term} {completed_term})\n\n",
            style="#8a8678",
        )

        # Status breakdown with themed labels
        text.append(f"{mission_term.title()} Status\n", style="bold #c9a227")
        text.append(f"  {available_term.title()}: {data.available}\n", style="#4a7c4e")
        text.append(
            f"  {in_progress_term.title().replace('_', ' ')}: {data.in_progress}\n",
            style="#3a5a8b",
        )
        text.append(f"  {locked_term.title()}: {data.locked}\n", style="#8b6914")
        text.append(
            f"  {completed_term.title()}: {data.completed}\n\n", style="dim #5a574d"
        )

        # Security summary
        if data.security_total > 0:
            text.append(f"Security {missions_term.title()}\n", style="bold #8b6914")
            text.append(
                f"  {data.security_completed}/{data.security_total} {completed_term}\n\n",  # noqa: E501
                style="#8a8678",
            )

        # Category breakdown with themed label
        text.append(f"By {category_term.title()}\n", style="bold #c9a227")
        for cat in data.categories:
            bar_filled = int(cat.percent / 10)
            bar_empty = 10 - bar_filled
            bar = "█" * bar_filled + "░" * bar_empty
            text.append(f"  {cat.display_name}:\n", style="#e8e4d9")
            text.append(f"    [{bar}] {cat.percent}% ", style="#8a8678")
            text.append(f"({cat.completed}/{cat.total})\n", style="dim #5a574d")
        text.append("\n")

        # Chains with themed label
        if data.chains:
            text.append(f"{chains_term.title()}\n", style="bold #c9a227")
            for chain in data.chains:
                status = "✓" if chain.completed_count == chain.mission_count else "○"
                text.append(
                    f"  {status} {chain.name}: ",
                    style="#e8e4d9",
                )
                text.append(
                    f"{chain.completed_count}/{chain.mission_count}\n",
                    style="#8a8678",
                )

        self._clear_and_set(text)

    def show_briefing(self, data: BriefingData) -> None:
        """Display the briefing (case file) view.

        Args:
            data: Briefing data to display.
        """
        text = Text()

        text.append("Case File\n", style="bold #c9a227")
        text.append("=" * 60 + "\n\n", style="#3d3d45")

        # Summary
        text.append("Intelligence Summary\n", style="bold #c9a227")
        text.append(f"{data.summary}\n\n", style="#e8e4d9")

        # Tech stack
        if data.tech_stack:
            text.append("Technology Stack\n", style="bold #c9a227")
            for tech in data.tech_stack:
                text.append(f"  • {tech}\n", style="#8a8678")
            text.append("\n")

        # Security posture
        if data.security_posture:
            text.append("Security Assessment\n", style="bold #c9a227")
            text.append(f"{data.security_posture}\n", style="#e8e4d9")

        self._clear_and_set(text)

    def show_completion(self, data: CompletionData) -> None:
        """Display mission completion message.

        Args:
            data: Completion data to display.
        """
        # Get themed terms
        mission_term = self.theme.vocab("mission")
        missions_term = self.theme.vocab("missions")
        completed_term = self.theme.vocab("completed")

        text = Text()

        # Header uses themed terms
        text.append(
            f"{mission_term.title()} {completed_term.title()}\n",
            style="bold #4a7c4e",
        )
        text.append("=" * 60 + "\n\n", style="#3d3d45")

        text.append(f"{data.mission_title}\n\n", style="#e8e4d9")

        # Narrative outro
        if data.narrative_outro:
            text.append(f"{data.narrative_outro}\n\n", style="italic #8a8678")

        # Unlocked missions
        if data.unlocked_titles:
            text.append(f"New {missions_term} unlocked:\n", style="bold #c9a227")
            for title in data.unlocked_titles:
                text.append(f"  • {title}\n", style="#4a7c4e")
            text.append("\n")

        # Progress summary
        text.append(
            f"Progress: {data.total_completed}/{data.total_missions} "
            f"{missions_term} {completed_term}\n",
            style="#8a8678",
        )

        self._clear_and_set(text)

    def show_error(self, message: str) -> None:
        """Display an error message.

        Args:
            message: Error message to display.
        """
        text = Text()
        text.append("Error\n", style="bold #8b3a3a")
        text.append(f"{message}\n", style="#e8e4d9")
        self._clear_and_set(text)

    def show_help(self, commands: list[CommandInfo]) -> None:
        """Display help with all commands in man-page style.

        Shows comprehensive reference with themed aliases prominently
        and canonical names as parenthetical reference.

        Args:
            commands: List of all available commands.
        """
        # Get themed terms
        campaign_term = self.theme.vocab("campaign")

        text = Text()

        # Title: man-page style
        text.append(
            f"UNFAMILIAR — {campaign_term.title()} Commands\n",
            style="bold #c9a227",
        )
        text.append("=" * 60 + "\n\n", style="#3d3d45")

        # Commands section
        text.append("COMMANDS\n", style="bold #c9a227")
        text.append("-" * 60 + "\n\n", style="#3d3d45")

        for cmd in commands:
            # Alias (bold) with canonical name (dim parenthetical)
            text.append(f"  {cmd.alias}", style="bold #e8e4d9")
            text.append(f" ({cmd.canonical})\n", style="dim #5a574d")
            # Description indented
            text.append(f"    {cmd.description}\n\n", style="#8a8678")

        # Keyboard shortcuts section
        text.append("KEYBOARD SHORTCUTS\n", style="bold #c9a227")
        text.append("-" * 60 + "\n\n", style="#3d3d45")

        shortcuts = [
            ("q", "Quit the application"),
            ("?", "Show this help"),
            ("Escape", "Cancel modal or defocus input"),
        ]

        for key, desc in shortcuts:
            text.append(f"  {key}", style="bold #e8e4d9")
            text.append(f" — {desc}\n", style="#8a8678")

        self._clear_and_set(text)

    def clear(self) -> None:
        """Clear the content area."""
        self._clear_and_set("")


__all__ = ["ContentArea"]
