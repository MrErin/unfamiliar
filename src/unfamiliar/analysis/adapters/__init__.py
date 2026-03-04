"""Language-specific adapters for AST parsing, import tracing, entry point detection."""

from unfamiliar.analysis.adapters.javascript_adapter import JavaScriptAdapter
from unfamiliar.analysis.adapters.python_adapter import (
    PythonAdapter,
    create_default_registry,
)
from unfamiliar.analysis.adapters.typescript_adapter import TypeScriptAdapter

__all__ = [
    "PythonAdapter",
    "TypeScriptAdapter",
    "JavaScriptAdapter",
    "create_default_registry",
]
