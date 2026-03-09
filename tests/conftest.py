"""Shared pytest fixtures for the unfamiliar test suite.

Provides fixtures for:
- In-memory SQLite database connections
- Repository instances
- Sample campaign data
- Tree-sitter parsers for TS/JS
"""

from __future__ import annotations

import contextlib
import multiprocessing
import sqlite3
from collections import namedtuple
from typing import TYPE_CHECKING

import pytest
from hypothesis import HealthCheck, settings

from unfamiliar.analysis.models import FileInfo, ParsedFile
from unfamiliar.constants import CampaignStatus
from unfamiliar.db.connection import init_database
from unfamiliar.db.repositories import (
    CampaignRepository,
    ChainRepository,
    FileSnapshotRepository,
    MissionFileRefRepository,
    MissionLinkRepository,
    MissionRepository,
    ModuleRepository,
)
from unfamiliar.models import Campaign

if TYPE_CHECKING:
    from tree_sitter import Node

    from unfamiliar.analysis.models import ParsedImport


with contextlib.suppress(RuntimeError):
    multiprocessing.set_start_method("fork")

# Suppress differing_executors health check globally (needed for mutmut)
settings.register_profile(
    "mutmut", suppress_health_check=[HealthCheck.differing_executors]
)
settings.load_profile("mutmut")

Repos = namedtuple(
    "Repos",
    [
        "campaign_repo",
        "module_repo",
        "mission_repo",
        "mission_file_ref_repo",
        "mission_link_repo",
        "chain_repo",
        "file_snapshot_repo",
    ],
)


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
        mission_file_ref_repo, mission_link_repo, chain_repo,
        and file_snapshot_repo.
    """
    return Repos(
        campaign_repo=CampaignRepository(db_conn),
        module_repo=ModuleRepository(db_conn),
        mission_repo=MissionRepository(db_conn),
        mission_file_ref_repo=MissionFileRefRepository(db_conn),
        mission_link_repo=MissionLinkRepository(db_conn),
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
        status=CampaignStatus.INITIALIZING,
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


# --- Other Helpers ---


def make_file_info(
    path: str,
    size_bytes: int = 100,
    content_hash: str = "abc123",
    language: str = "python",
) -> FileInfo:
    """Create a FileInfo dict for testing."""
    return FileInfo(
        path=path,
        language=language,
        size_bytes=size_bytes,
        content_hash=content_hash,
    )


def make_parsed_file(
    path: str,
    complexity: int = 0,
    imports: list[ParsedImport] | None = None,
) -> ParsedFile:
    """Create a ParsedFile dict for testing."""
    return ParsedFile(
        path=path,
        language="python",
        imports=imports or [],
        definitions=[],
        entry_points=[],
        complexity=complexity,
        line_count=10,
    )
