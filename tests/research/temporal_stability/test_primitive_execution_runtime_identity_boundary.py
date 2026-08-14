from __future__ import annotations

import ast
from pathlib import Path


MODULE = Path(
    "src/research/temporal_stability/"
    "primitive_execution_runtime.py"
)


PRIVATE_IDENTITY_NAMES = {
    "_carrier_identity",
    "_implementation_identity",
    "_input_identity",
    "_output_identity",
    "_trace_identity",
}


def test_runtime_does_not_import_private_identity_from_trace() -> None:
    tree = ast.parse(MODULE.read_text())

    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom):
            continue

        if node.module != "primitive_execution_trace":
            continue

        imported_names = {
            alias.name
            for alias in node.names
        }

        assert not PRIVATE_IDENTITY_NAMES.intersection(
            imported_names
        )
