from __future__ import annotations

import ast
from pathlib import Path


MODULES = (
    Path(
        "src/research/temporal_stability/"
        "primitive_execution_evidence_verifier.py"
    ),
    Path(
        "src/research/temporal_stability/"
        "primitive_execution_evidence_view.py"
    ),
)


def test_execution_stage_sequence_is_owned_by_contract_module() -> None:
    for module_path in MODULES:
        tree = ast.parse(module_path.read_text())

        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if (
                        isinstance(target, ast.Name)
                        and target.id == "_STAGES"
                    ):
                        raise AssertionError(
                            f"{module_path} defines private stage authority"
                        )


def test_execution_stage_sequence_modules_import_contract_authority() -> None:
    for module_path in MODULES:
        tree = ast.parse(module_path.read_text())

        imports_contract = False

        for node in ast.walk(tree):
            if not isinstance(node, ast.ImportFrom):
                continue

            if node.module == "primitive_execution_contract":
                names = {
                    alias.name
                    for alias in node.names
                }
                if "EXECUTION_VALIDATION_STAGE_SEQUENCE" in names:
                    imports_contract = True

        assert imports_contract, (
            f"{module_path} does not import "
            "EXECUTION_VALIDATION_STAGE_SEQUENCE"
        )
