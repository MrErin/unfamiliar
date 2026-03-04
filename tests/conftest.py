"""Shared pytest fixtures for the unfamiliar test suite.

Provides fixtures for:
- In-memory SQLite database connections
- Repository instances
- Sample campaign data
- Tree-sitter parsers for TS/JS
"""

from __future__ import annotations

import sqlite3
from collections import namedtuple
from typing import TYPE_CHECKING

import pytest

from unfamiliar.db.connection import init_database
from unfamiliar.db.repositories import (
    CampaignRepository,
    ChainRepository,
    FileSnapshotRepository,
    MissionRepository,
    ModuleRepository,
)
from unfamiliar.models import Campaign

if TYPE_CHECKING:
    from tree_sitter import Node


# --- Database Fixtures ---


@pytest.fixture
def db_conn():
    """Create an in-memory SQLite database with schema initialized.

    Yields:
        sqlite3.Connection: Connection with foreign keys enabled and
            row_factory set to sqlite3.Row.
    """
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    init_database(conn)
    yield conn
    conn.close()


@pytest.fixture
def all_repos(db_conn):
    """Create all repository instances for testing.

    Returns:
        namedtuple with campaign_repo, module_repo, mission_repo,
        chain_repo, and file_snapshot_repo.
    """
    Repos = namedtuple(
        "Repos",
        [
            "campaign_repo",
            "module_repo",
            "mission_repo",
            "chain_repo",
            "file_snapshot_repo",
        ],
    )
    return Repos(
        campaign_repo=CampaignRepository(db_conn),
        module_repo=ModuleRepository(db_conn),
        mission_repo=MissionRepository(db_conn),
        chain_repo=ChainRepository(db_conn),
        file_snapshot_repo=FileSnapshotRepository(db_conn),
    )


@pytest.fixture
def sample_campaign(all_repos):
    """Create a minimal valid Campaign for testing.

    Returns:
        Campaign: Created campaign with id populated.
    """
    campaign = Campaign(
        repo_path="/tmp/test-repo",
        status="initializing",
    )
    return all_repos.campaign_repo.create(campaign)


# --- Tree-sitter Parser Fixtures ---


@pytest.fixture
def ts_parser():
    """Create a tree-sitter Parser with TypeScript language.

    Yields:
        Parser: Configured for TypeScript parsing.
    """
    import tree_sitter_typescript as tsts
    from tree_sitter import Language, Parser

    language = Language(tsts.language_typescript())
    parser = Parser(language)
    yield parser


@pytest.fixture
def js_parser():
    """Create a tree-sitter Parser with JavaScript language.

    Yields:
        Parser: Configured for JavaScript parsing.
    """
    import tree_sitter_javascript as tsjs
    from tree_sitter import Language, Parser

    language = Language(tsjs.language())
    parser = Parser(language)
    yield parser


# --- Helper Functions for Tree-sitter Tests ---


def parse_ts(source: str, ts_parser) -> Node:
    """Parse TypeScript source string and return root node.

    Args:
        source: TypeScript source code as string.
        ts_parser: Tree-sitter parser fixture.

    Returns:
        Node: Root node of the parse tree.
    """
    return ts_parser.parse(source.encode()).root_node


def parse_js(source: str, js_parser) -> Node:
    """Parse JavaScript source string and return root node.

    Args:
        source: JavaScript source code as string.
        js_parser: Tree-sitter parser fixture.

    Returns:
        Node: Root node of the parse tree.
    """
    return js_parser.parse(source.encode()).root_node
