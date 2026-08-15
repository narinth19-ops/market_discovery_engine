from __future__ import annotations

import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RESULT = (
    ROOT
    / "src"
    / "research"
    / "temporal_stability"
    / "primitive_execution_result.py"
)


def test_result_does_not_define_private_contract_identity_wrapper() -> None:
    tree = ast.parse(RESULT.read_text())

    defined_functions = {
        node.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }

    assert "_contract_identity" not in defined_functions
