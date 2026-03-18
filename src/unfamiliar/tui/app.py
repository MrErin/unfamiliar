"""Main TUI application — UnfamiliarApp.

Composes all widgets into the investigation layout:
- InvestigationHeader (top)
- Horizontal container:
  - ContentArea (main, flexible)
  - CommandReference (right, fixed width)
- CommandInput (bottom)

Handles command routing and dispatch.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal

from unfamiliar.campaign.missions import complete_mission, unlock_mission
from unfamiliar.db import CampaignDB, open_campaign_db
from unfamiliar.tui.commands import CommandRouter
from unfamiliar.tui.queries import (
    load_available_missions,
    load_briefing_data,
    load_header_data,
    load_mission_detail,
    load_status_data,
)
from unfamiliar.tui.themes import get_theme
from unfamiliar.tui.views import CompletionData
from unfamiliar.tui.widgets import (
    CommandInput,
    CommandReference,
    CommandSubmitted,
    ContentArea,
    InvestigationHeader,
)

if TYPE_CHECKING:
    from pathlib import Path

    from unfamiliar.models import Campaign


class UnfamiliarApp(App):
    """Main TUI application for the Unfamiliar investigation tool.

    Layout:
    - Header: Campaign info and progress
    - Main area: ContentArea (left) + CommandReference (right)
    - Input: Command input at bottom

    Attributes:
        campaign_dir: Path to the campaign directory.
        campaign_id: ID of the campaign to load.
        db: Open campaign database.
        campaign: Loaded campaign model.
        theme: Theme configuration.
        router: Command router for parsing input.
        current_mission_id: ID of the currently selected/in-progress mission.
    """

    CSS_PATH = None  # Will be set dynamically from theme

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("?", "help", "Help"),
        ("escape", "cancel", "Cancel"),
    ]

    def __init__(
        self,
        campaign_dir: Path,
        campaign_id: int,
        *,
        theme_name: str = "film_noir",
    ) -> None:
        """Initialize the TUI application.

        Args:
            campaign_dir: Path to the campaign directory.
            campaign_id: ID of the campaign to load.
            theme_name: Name of the theme to use (default: film_noir).
        """
        # Load theme BEFORE super().__init__() so CSS_PATH is set before compose()
        self.theme_config = get_theme(theme_name)
        self.CSS_PATH = self.theme_config.css_path
        self.router = CommandRouter(self.theme_config)

        super().__init__()

        self.campaign_dir = campaign_dir
        self.campaign_id = campaign_id

        # Will be set in on_mount
        self.db: CampaignDB | None = None
        self.campaign: Campaign | None = None
        self.current_mission_id: int | None = None

    def compose(self) -> ComposeResult:
        """Compose the application layout."""
        yield InvestigationHeader(id="main-header")
        with Container(id="main-container"), Horizontal(id="content-row"):
            yield ContentArea(id="main-content")
            yield CommandReference(id="command-ref")
        yield CommandInput(id="command-input")

    def on_mount(self) -> None:
        """Initialize the application on mount."""
        # Open database
        self.db = open_campaign_db(self.campaign_dir)

        # Load campaign
        self.campaign = self.db.campaign_repo.get(self.campaign_id)
        if self.campaign is None:
            self._show_error(f"Campaign {self.campaign_id} not found")
            return

        # Update header
        header_data = load_header_data(self.db, self.campaign)
        self.query_one(InvestigationHeader).update_data(header_data)

        # Update command reference
        commands = self.router.get_commands()
        self.query_one(CommandReference).update_commands(commands)

        # Show welcome message
        self.query_one(ContentArea).show_welcome(header_data.campaign_name)

    def on_unmount(self) -> None:
        """Clean up on unmount."""
        if self.db is not None:
            self.db.conn.close()

    def on_command_submitted(self, event: CommandSubmitted) -> None:
        """Handle command submission.

        Args:
            event: The command submitted event.
        """
        if self.router is None:
            return

        # Parse the command
        canonical, args = self.router.parse(event.command)

        # Dispatch to handler
        handler_name = f"_handle_{canonical.replace(' ', '_')}"
        handler = getattr(self, handler_name, None)

        if handler:
            handler(args)
        else:
            self._handle_unknown(event.command)

    # --- Command Handlers ---

    def _handle_next(self, args: list[str]) -> None:
        """Handle 'next' command — show available missions."""
        if self.db is None:
            return

        missions = load_available_missions(self.db, self.campaign_id)
        self.query_one(ContentArea).show_missions(missions)

    def _handle_complete(self, args: list[str]) -> None:
        """Handle 'complete' command — complete current mission."""
        if self.db is None or self.campaign is None:
            return

        if self.current_mission_id is None:
            self.query_one(ContentArea).show_error(
                "No mission in progress. Use 'next' to pick a lead."
            )
            return

        # Complete the mission
        result = complete_mission(self.db, self.current_mission_id)

        # Get mission detail for outro
        mission = self.db.mission_repo.get(self.current_mission_id)
        if mission is None:
            return

        # Get unlocked mission titles
        unlocked_titles = []
        for unlocked_id in result.unlocked_ids:
            unlocked = self.db.mission_repo.get(unlocked_id)
            if unlocked:
                unlocked_titles.append(unlocked.title_plain)

        # Get progress
        progress = load_header_data(self.db, self.campaign)

        # Show completion
        completion_data = CompletionData(
            mission_title=mission.title,
            narrative_outro=mission.narrative_outro or "Lead closed.",
            unlocked_titles=unlocked_titles,
            new_available=len(result.unlocked_ids),
            total_completed=progress.completed,
            total_missions=progress.total,
        )
        self.query_one(ContentArea).show_completion(completion_data)

        # Clear current mission
        self.current_mission_id = None

        # Update header
        self.query_one(InvestigationHeader).update_data(progress)

    def _handle_status(self, args: list[str]) -> None:
        """Handle 'status' command — show case board."""
        if self.db is None or self.campaign is None:
            return

        status_data = load_status_data(self.db, self.campaign)
        self.query_one(ContentArea).show_status(status_data)

    def _handle_briefing(self, args: list[str]) -> None:
        """Handle 'briefing' command — show case file."""
        if self.db is None:
            return

        briefing_data = load_briefing_data(self.db, self.campaign_id)
        self.query_one(ContentArea).show_briefing(briefing_data)

    def _handle_mission(self, args: list[str]) -> None:
        """Handle 'mission' command — show current mission details."""
        if self.db is None:
            return

        if self.current_mission_id is None:
            self.query_one(ContentArea).show_error(
                "No active lead. Use 'next' to see available leads."
            )
            return

        try:
            detail = load_mission_detail(self.db, self.current_mission_id)
            self.query_one(ContentArea).show_mission_detail(detail)
        except ValueError as e:
            self.query_one(ContentArea).show_error(str(e))

    def _handle_notebook(self, args: list[str]) -> None:
        """Handle 'notebook' command — print notebook path (v1.1 placeholder)."""
        notebook_path = self.campaign_dir / "notebook.md"
        self.query_one(ContentArea).show_text(
            f"[dim]Notebook (v1.1 feature):[/]\n{notebook_path}"
        )

    def _handle_unlock(self, args: list[str]) -> None:
        """Handle 'unlock' command — force unlock a mission."""
        if self.db is None:
            return

        if not args:
            self.query_one(ContentArea).show_error(
                "Usage: unlock <mission_id>\nExample: unlock 42"
            )
            return

        try:
            mission_id = int(args[0])
        except ValueError:
            self.query_one(ContentArea).show_error(
                f"Invalid mission ID: {args[0]}. Must be a number."
            )
            return

        try:
            unlock_mission(self.db, mission_id)
            mission = self.db.mission_repo.get(mission_id)
            if mission:
                self.query_one(ContentArea).show_text(
                    f"[bold color('#4a7c4e')]Unlocked:[/] {mission.title}"
                )
                # Update header
                if self.campaign:
                    progress = load_header_data(self.db, self.campaign)
                    self.query_one(InvestigationHeader).update_data(progress)
        except Exception as e:
            self.query_one(ContentArea).show_error(f"Failed to unlock: {e}")

    def _handle_help(self, args: list[str]) -> None:
        """Handle 'help' command — show all commands."""
        if self.router is None:
            return

        commands = self.router.get_commands()
        self.query_one(ContentArea).show_help(commands)

    def _handle_quit(self, args: list[str]) -> None:
        """Handle 'quit' command — exit app."""
        self.exit()

    def _handle_end_campaign(self, args: list[str]) -> None:
        """Handle 'end campaign' command — close campaign and exit."""
        if self.db is None or self.campaign is None:
            return

        # TODO: Generate final report
        self.query_one(ContentArea).show_text(
            "[bold color('#c9a227')]Case Closed[/]\n\n"
            "The investigation has concluded.\n"
            "Thank you for your service, Detective."
        )
        # Exit after a moment
        self.call_later(2.0, self.exit)

    def _handle_unknown(self, raw: str) -> None:
        """Handle unknown command."""
        self.query_one(ContentArea).show_error(
            f"Unknown command: '{raw}'\n\n"
            "Type 'help' or 'call in a marker' to see available commands."
        )

    # --- Action Handlers ---

    def action_quit(self) -> None:
        """Handle quit action (q key)."""
        self.exit()

    def action_help(self) -> None:
        """Handle help action (? key)."""
        self._handle_help([])

    def action_cancel(self) -> None:
        """Handle cancel action (escape key)."""
        # Clear any modal or return to main view
        pass

    # --- Helper Methods ---

    def _show_error(self, message: str) -> None:
        """Display an error message in the content area.

        Args:
            message: Error message to display.
        """
        self.query_one(ContentArea).show_error(message)


def run_tui(campaign_dir: Path, campaign_id: int) -> None:
    """Launch the TUI application.

    Args:
        campaign_dir: Path to the campaign directory.
        campaign_id: ID of the campaign to load.
    """
    app = UnfamiliarApp(campaign_dir=campaign_dir, campaign_id=campaign_id)
    app.run()


__all__ = ["UnfamiliarApp", "run_tui"]
