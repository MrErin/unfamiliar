"""Language-specific adapters for AST parsing, import tracing, entry point detection."""

from unfamiliar.analysis.adapters.python_adapter import (
    PythonAdapter,
    create_default_registry,
)

__all__ = ["PythonAdapter", "create_default_registry"]
