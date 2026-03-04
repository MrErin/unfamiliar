"""Shared tree-sitter parsing utilities for JavaScript and TypeScript adapters.

This internal module provides common functions for extracting structured data
from tree-sitter parse trees. Both TypeScriptAdapter and JavaScriptAdapter
delegate to these functions to avoid code duplication.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from unfamiliar.analysis.models import EntryPoint, FunctionDef, ParsedImport
from unfamiliar.constants import EntryType

if TYPE_CHECKING:
    from collections.abc import Generator

    from tree_sitter import Node

logger = logging.getLogger(__name__)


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




def _get_node_text(node: Node) -> str:
    """Safely get text content from a node."""
    text = node.text
    if text is None:
        return ""
    return text.decode("utf-8", errors="replace")


def extract_es_imports(root: Node, source_path: str) -> list[ParsedImport]:
    """Extract ES module import statements from a tree-sitter parse tree.

    Handles:
    - import x from 'module'
    - import { a, b } from 'module'
    - import * as x from 'module'
    - import 'module' (side-effect imports)

    Args:
        root: The root node of the parsed JS/TS file.
        source_path: Path of the file being parsed (for ParsedImport.source_path).

    Returns:
        List of ParsedImport objects for each import statement.
    """
    imports: list[ParsedImport] = []

    for node in traverse(root):
        if node.type == "import_statement":
            import_info = _parse_es_import(node, source_path)
            if import_info:
                imports.append(import_info)

    return imports


def _parse_es_import(node: Node, source_path: str) -> ParsedImport | None:
    """Parse a single ES import statement node."""
    source_str = None
    names: list[str] = []

    # Find the source string (the module path)
    for child in node.children:
        if child.type == "string":
            source_str = _get_string_content(child)
            break

    if source_str is None:
        return None

    # Determine if relative
    is_relative = source_str.startswith(".")

    # Extract imported names from import_clause
    for child in node.children:
        if child.type == "import_clause":
            names = _extract_import_names(child)
            break

    return ParsedImport(
        source_path=source_path,
        target=source_str,
        is_relative=is_relative,
        names=names,
    )


def _extract_import_names(import_clause: Node) -> list[str]:
    """Extract names from an import_clause node."""
    names: list[str] = []

    for child in import_clause.children:
        if child.type == "identifier":
            # import x from 'module'
            names.append(_get_node_text(child))
        elif child.type == "named_imports":
            # import { a, b } from 'module'
            for spec in child.children:
                if spec.type == "import_specifier":
                    name_node = spec.child_by_field_name("name")
                    if name_node:
                        names.append(_get_node_text(name_node))
        elif child.type == "namespace_import":
            # import * as x from 'module'
            names.append("*")

    return names


def extract_require_imports(root: Node, source_path: str) -> list[ParsedImport]:
    """Extract CommonJS require() calls from a tree-sitter parse tree.

    Only captures require() calls with string literal arguments.
    Dynamic require(require(variable)) is not captured.

    Args:
        root: The root node of the parsed JS file.
        source_path: Path of the file being parsed.

    Returns:
        List of ParsedImport objects for each require() call.
    """
    imports: list[ParsedImport] = []

    for node in traverse(root):
        if node.type == "call_expression":
            func = node.child_by_field_name("function")
            if func and _get_node_text(func) == "require":
                args = node.child_by_field_name("arguments")
                if args:
                    for arg in args.children:
                        if arg.type == "string":
                            source_str = _get_string_content(arg)
                            if source_str:
                                is_relative = source_str.startswith(".")
                                imports.append(
                                    ParsedImport(
                                        source_path=source_path,
                                        target=source_str,
                                        is_relative=is_relative,
                                        names=[],
                                    )
                                )
                            break

    return imports


def _get_string_content(node: Node) -> str | None:
    """Extract the content of a string literal node (without quotes)."""
    text = _get_node_text(node)
    if len(text) >= 2 and text[0] in ('"', "'", "`"):
        return text[1:-1]
    return text if text else None


def extract_definitions(root: Node) -> list[FunctionDef]:
    """Extract function, class, and method definitions from a tree-sitter tree.

    Captures:
    - function_declaration
    - generator_function_declaration
    - class_declaration
    - abstract_class_declaration (TS)
    - method_definition (inside class_body)
    - arrow_function inside variable_declarator

    Args:
        root: The root node of the parsed JS/TS file.

    Returns:
        List of FunctionDef objects for each definition.
    """
    definitions: list[FunctionDef] = []

    for node in traverse(root):
        if node.type in ("class_declaration", "abstract_class_declaration"):
            name_node = node.child_by_field_name("name")
            if name_node:
                class_name = _get_node_text(name_node)

                definitions.append(
                    FunctionDef(
                        name=class_name,
                        line_start=node.start_point.row + 1,
                        line_end=node.end_point.row + 1,
                        is_async=False,
                        kind="class",
                    )
                )

                # Extract methods from class body
                body = node.child_by_field_name("body")
                if body:
                    for child in body.children:
                        if child.type == "method_definition":
                            method_def = _extract_method(child, class_name)
                            if method_def:
                                definitions.append(method_def)

        elif node.type in ("function_declaration", "generator_function_declaration"):
            name_node = node.child_by_field_name("name")
            if name_node:
                func_name = _get_node_text(name_node)
                is_async = _has_async_modifier(node)

                definitions.append(
                    FunctionDef(
                        name=func_name,
                        line_start=node.start_point.row + 1,
                        line_end=node.end_point.row + 1,
                        is_async=is_async,
                        kind="function",
                    )
                )

        elif node.type == "variable_declarator":
            # Arrow function: const foo = () => {}
            name_node = node.child_by_field_name("name")
            value_node = node.child_by_field_name("value")

            if name_node and value_node and value_node.type == "arrow_function":
                var_name = _get_node_text(name_node)
                is_async = _has_async_modifier(value_node)

                definitions.append(
                    FunctionDef(
                        name=var_name,
                        line_start=node.start_point.row + 1,
                        line_end=node.end_point.row + 1,
                        is_async=is_async,
                        kind="function",
                    )
                )

    return definitions


def _extract_method(node: Node, class_name: str) -> FunctionDef | None:
    """Extract a method definition from a method_definition node."""
    name_node = node.child_by_field_name("name")
    if not name_node:
        return None

    method_name = _get_node_text(name_node)
    is_async = _has_async_modifier(node)

    return FunctionDef(
        name=f"{class_name}.{method_name}",
        line_start=node.start_point.row + 1,
        line_end=node.end_point.row + 1,
        is_async=is_async,
        kind="method",
    )


def _has_async_modifier(node: Node) -> bool:
    """Check if a function/method has the async modifier."""
    return any(child.type == "async" for child in node.children)


def extract_entry_points(root: Node, file_path: str) -> list[EntryPoint]:
    """Detect entry points in JS/TS files.

    Detection heuristics:
    - Express/Fastify/Koa app creation (EntryType.API_ROUTE)
    - app.listen() calls (EntryType.API_ROUTE)
    - Default export in index file (EntryType.MAIN)
    - if (require.main === module) pattern (EntryType.MAIN)

    Args:
        root: The root node of the parsed JS/TS file.
        file_path: Path of the file being analyzed.

    Returns:
        List of EntryPoint objects for detected entry points.
    """
    entry_points: list[EntryPoint] = []
    file_name = file_path.split("/")[-1] if "/" in file_path else file_path
    is_index = file_name in ("index.js", "index.ts", "index.jsx", "index.tsx")

    for node in traverse(root):
        # Check for app creation: const app = express(), const app = fastify()
        if node.type == "variable_declarator":
            name_node = node.child_by_field_name("name")
            value_node = node.child_by_field_name("value")

            if name_node and value_node and value_node.type == "call_expression":
                var_name = _get_node_text(name_node)
                func = value_node.child_by_field_name("function")

                if func:
                    func_name = _get_node_text(func)
                    if func_name in ("express", "fastify", "Fastify"):
                        entry_points.append(
                            EntryPoint(
                                file_path=file_path,
                                entry_type=EntryType.API_ROUTE,
                                description=f"Express/Fastify app creation: {var_name}",
                                line=node.start_point.row + 1,
                            )
                        )
                    elif func_name == "Koa":
                        entry_points.append(
                            EntryPoint(
                                file_path=file_path,
                                entry_type=EntryType.API_ROUTE,
                                description=f"Koa app creation: {var_name}",
                                line=node.start_point.row + 1,
                            )
                        )

        # Check for new Koa()
        if node.type == "new_expression":
            constructor = node.child_by_field_name("constructor")
            if constructor:
                ctor_name = _get_node_text(constructor)
                if ctor_name == "Koa":
                    entry_points.append(
                        EntryPoint(
                            file_path=file_path,
                            entry_type=EntryType.API_ROUTE,
                            description="Koa app creation (new Koa())",
                            line=node.start_point.row + 1,
                        )
                    )

        # Check for app.listen() calls
        if node.type == "call_expression":
            func = node.child_by_field_name("function")
            if func and func.type == "member_expression":
                obj = func.child_by_field_name("object")
                prop = func.child_by_field_name("property")

                if obj and prop:
                    obj_name = _get_node_text(obj)
                    prop_name = _get_node_text(prop)

                    if prop_name == "listen" and obj_name in ("app", "server"):
                        entry_points.append(
                            EntryPoint(
                                file_path=file_path,
                                entry_type=EntryType.API_ROUTE,
                                description=f"{obj_name}.listen() call",
                                line=node.start_point.row + 1,
                            )
                        )

        # Check for default export in index file
        if node.type == "export_statement" and is_index:
            for child in node.children:
                if child.type == "export_clause":
                    for clause_child in child.children:
                        if clause_child.type == "export_default":
                            entry_points.append(
                                EntryPoint(
                                    file_path=file_path,
                                    entry_type=EntryType.MAIN,
                                    description="Default export in index file",
                                    line=node.start_point.row + 1,
                                )
                            )
                            break

        # Check for require.main === module pattern (CommonJS entry)
        if node.type == "if_statement":
            condition = node.child_by_field_name("condition")
            if condition:
                condition_text = _get_node_text(condition)
                if "require.main" in condition_text and "module" in condition_text:
                    entry_points.append(
                        EntryPoint(
                            file_path=file_path,
                            entry_type=EntryType.MAIN,
                            description="if (require.main === module) pattern",
                            line=node.start_point.row + 1,
                        )
                    )

    return entry_points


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
                op_text = _get_node_text(op)
                if op_text in ("&&", "||"):
                    complexity += 1

    return complexity
