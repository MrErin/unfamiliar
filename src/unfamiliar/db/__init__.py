"""SQLite repository layer for campaign persistence and queries.

Primary entry point is open_campaign_db(), which opens/initializes
the database and returns all repositories in a single call.
"""

from __future__ import annotations

import sqlite3  # noqa: TCH003
from pathlib import Path  # noqa: TCH003

from unfamiliar.db.connection import DatabaseError, init_database, open_database
from unfamiliar.db.repositories import (
    CampaignRepository,
    ChainRepository,
    FileSnapshotRepository,
    MissionRepository,
    ModuleRepository,
)

__all__ = [
    "CampaignRepository",
    "ChainRepository",
    "DatabaseError",
    "FileSnapshotRepository",
    "MissionRepository",
    "ModuleRepository",
    "open_campaign_db",
]


def open_campaign_db(
    campaign_dir: Path,
    repo_path: str | None = None,
) -> tuple[
    sqlite3.Connection,
    CampaignRepository,
    ModuleRepository,
    MissionRepository,
    ChainRepository,
    FileSnapshotRepository,
]:
    """Open/initialize a campaign database and return all repositories.

    This is the primary entry point for the db package. It:
    1. Opens or creates the SQLite database in the campaign directory
    2. Initializes the schema if the database is new
    3. Creates the .repo_path marker file if repo_path is provided
    4. Returns the connection and all repository instances

    Args:
        campaign_dir: Path to the campaign directory
                      (e.g., ~/.unfamiliar/campaigns/<name>-<hash>/)
        repo_path: Absolute path to the repository. If provided and the
                   .repo_path marker doesn't exist, it will be created.

    Returns:
        A tuple of (connection, campaign_repo, module_repo, mission_repo,
                    chain_repo, file_snapshot_repo)

    Raises:
        DatabaseError: If the directory doesn't exist or isn't writable.

    Example:
        >>> conn, campaign_repo, module_repo, mission_repo, chain_repo, \\
        ...     snapshot_repo = open_campaign_db(campaign_dir, repo_path=str(repo))
        >>> campaign = campaign_repo.create(Campaign(repo_path=str(repo)))
        >>> conn.close()
    """
    db_path = campaign_dir / "campaign.db"

    # Open and initialize the database
    conn = open_database(db_path)
    init_database(conn)

    # Create .repo_path marker if repo_path is provided and marker doesn't exist
    if repo_path:
        marker_path = campaign_dir / ".repo_path"
        if not marker_path.exists():
            try:
                marker_path.write_text(repo_path)
                marker_path.chmod(0o600)
            except OSError:
                # Non-fatal - marker file is for convenience only
                pass

    # Create all repositories
    return (
        conn,
        CampaignRepository(conn),
        ModuleRepository(conn),
        MissionRepository(conn),
        ChainRepository(conn),
        FileSnapshotRepository(conn),
    )
