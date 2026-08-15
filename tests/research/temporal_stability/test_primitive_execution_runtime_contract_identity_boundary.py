from __future__ import annotations

import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RUNTIME = (
    ROOT
    / "src"
    / "research"
    / "temporal_stability"
    / "primitive_execution_runtime.py"
)


def test_runtime_does_not_import_private_contract_identity_from_result() -> None:
    tree = ast.parse(RUNTIME.read_text())

    imported = set()

    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom):
            continue
        if node.module != "primitive_execution_result":
            continue
        imported.update(alias.name for alias in node.names)

    assert "_contract_identity" not in imported
