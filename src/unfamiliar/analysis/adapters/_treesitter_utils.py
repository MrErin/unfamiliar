"""Core tree-sitter utilities shared by all TS/JS adapter modules

Provides tree traversal, text extraction, and complexity calculation.
Import-specific functions are in _ts_imports.py.
Definition extraction is in _ts_definitions.py.
Entry point detection is in _ts_entry_points.py.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator

    from tree_sitter import Node


def traverse(root: Node) -> Generator[Node, None, None]:
    """Depth-first traversal of a tree-sitter parse tree.

    Uses TreeCursor for iterative traversal (no stack overflow on deep trees).

    Args:
        root: The root node of the parse tree.

    Yields:
        Each node in the tree exactly once, root first.
    """
    cursor = root.walk()
    while True:
        node = cursor.node
        if node is None:
            return  # Safety check - should never happen with valid cursor
        yield node
        if cursor.goto_first_child() or cursor.goto_next_sibling():
            continue
        while True:
            if not cursor.goto_parent():
                return
            if cursor.goto_next_sibling():
                break


def get_node_text(node: Node) -> str:
    """Safely get text content from a node."""
    if node is None:
        return ""
    text = node.text
    if text is None:
        return ""
    return text.decode("utf-8", errors="replace")


def calculate_complexity(root: Node) -> int:
    """Calculate approximate cyclomatic complexity for JS/TS.

    Counts branching nodes:
    - if_statement
    - for_statement, for_in_statement, for_of_statement
    - while_statement, do_statement
    - switch_case
    - catch_clause
    - ternary_expression
    - && and || binary expressions

    Args:
        root: The root node of the parsed JS/TS file.

    Returns:
        Cyclomatic complexity score (>= 0).
    """
    complexity = 0
    branching_types = {
        "if_statement",
        "for_statement",
        "for_in_statement",
        "for_of_statement",
        "while_statement",
        "do_statement",
        "switch_case",
        "catch_clause",
        "ternary_expression",
    }

    for node in traverse(root):
        if node.type in branching_types:
            complexity += 1
        elif node.type == "binary_expression":
            # Count && and ||
            op = node.child_by_field_name("operator")
            if op:
                op_text = get_node_text(op)
                if op_text in ("&&", "||"):
                    complexity += 1

    return complexity
