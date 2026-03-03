"""CLI entry points for the Unfamiliar tool. Uses Typer for command routing."""

from pathlib import Path

import typer

from unfamiliar import __version__
from unfamiliar.config import ConfigError, load_config

app = typer.Typer(
    name="unfamiliar",
    help="AI-powered codebase onboarding tool with gamified investigation missions.",
)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"unfamiliar {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool | None = typer.Option(
        None,
        "--version",
        "-V",
        callback=_version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
) -> None:
    """AI-powered codebase onboarding tool with gamified investigation missions."""


@app.command()
def investigate(
    repo_path: Path = typer.Argument(  # noqa: B008
        ...,
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
        help="Path to the codebase repository to investigate.",
    ),
) -> None:
    """Start a new investigation or resume an existing one.

    Analyzes the codebase and launches an interactive TUI session with
    gamified missions to guide you through understanding the code.
    """
    _validate_git_repo(repo_path)

    try:
        load_config()
    except ConfigError as exc:
        typer.secho(f"Configuration error: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1) from None

    typer.secho(
        f"[placeholder] Would start investigation for: {repo_path}",
        fg=typer.colors.YELLOW,
    )


@app.command()
def campaigns() -> None:
    """List all saved campaigns.

    Shows campaign name, repository, status, and last activity date.
    """
    try:
        load_config()
    except ConfigError as exc:
        typer.secho(f"Configuration error: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1) from None

    typer.secho("[placeholder] Would list all saved campaigns", fg=typer.colors.YELLOW)


@app.command()
def resume() -> None:
    """Resume the most recent active campaign.

    Opens the TUI for the last campaign that was in progress.
    """
    try:
        load_config()
    except ConfigError as exc:
        typer.secho(f"Configuration error: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1) from None

    typer.secho(
        "[placeholder] Would resume most recent campaign",
        fg=typer.colors.YELLOW,
    )


@app.command()
def reconnect(
    campaign: str = typer.Argument(..., help="Campaign name or ID to reconnect."),  # noqa: B008
    new_path: Path = typer.Argument(  # noqa: B008
        ...,
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
        help="New repository path for the campaign.",
    ),
) -> None:
    """Re-link an orphaned campaign to a new repository path.

    Use when a campaign's original repository has moved or renamed.
    """
    _validate_git_repo(new_path)

    try:
        load_config()
    except ConfigError as exc:
        typer.secho(f"Configuration error: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1) from None

    typer.secho(
        f"[placeholder] Would reconnect campaign '{campaign}' to: {new_path}",
        fg=typer.colors.YELLOW,
    )


@app.command()
def upgrade(
    campaign: str | None = typer.Argument(  # noqa: B008
        None, help="Campaign name or ID to upgrade. If omitted, upgrades all."
    ),
) -> None:
    """Upgrade an older campaign to the current schema version.

    Ensures compatibility when the data model changes between releases.
    """
    try:
        load_config()
    except ConfigError as exc:
        typer.secho(f"Configuration error: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1) from None

    if campaign:
        typer.secho(
            f"[placeholder] Would upgrade campaign: {campaign}",
            fg=typer.colors.YELLOW,
        )
    else:
        typer.secho("[placeholder] Would upgrade all campaigns", fg=typer.colors.YELLOW)


def _validate_git_repo(path: Path) -> None:
    """Verify that a path is a git repository."""
    git_dir = path / ".git"
    if not git_dir.exists():
        typer.secho(
            f"Error: '{path}' is not a git repository.",
            fg=typer.colors.RED,
            err=True,
        )
        raise typer.Exit(1)
