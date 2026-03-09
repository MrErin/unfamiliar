"""Analysis adapters package.

Provides language-specific analysis adapters for static analysis.
"""

from unfamiliar.analysis.adapters._treesitter_utils import (
    calculate_complexity,
    get_node_text,
    traverse,
)
from unfamiliar.analysis.adapters._ts_definitions import extract_definitions
from unfamiliar.analysis.adapters._ts_entry_points import extract_entry_points
from unfamiliar.analysis.adapters._ts_imports import (
    extract_es_imports,
    extract_require_imports,
)
from unfamiliar.analysis.adapters.javascript_adapter import JavaScriptAdapter
from unfamiliar.analysis.adapters.protocol import AdapterRegistry
from unfamiliar.analysis.adapters.python_adapter import PythonAdapter
from unfamiliar.analysis.adapters.typescript_adapter import TypeScriptAdapter

__all__ = [
    # Core utilities
    "traverse",
    "get_node_text",
    "calculate_complexity",
    # Import extraction
    "extract_es_imports",
    "extract_require_imports",
    # Definition extraction
    "extract_definitions",
    # Entry point detection
    "extract_entry_points",
]


def create_default_registry() -> AdapterRegistry:
    """Create and populate a registry with all language adapters.

    Returns:
        AdapterRegistry with PythonAdapter, TypeScriptAdapter, and
        JavaScriptAdapter registered.
    """
    registry = AdapterRegistry()
    registry.register(PythonAdapter())
    registry.register(TypeScriptAdapter())
    registry.register(JavaScriptAdapter())
    return registry
