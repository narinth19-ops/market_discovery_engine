"""RED contract for runtime-to-invocation bridge."""

from __future__ import annotations

import inspect

from pathlib import Path


MODULE = (
    "src/research/temporal_stability/"
    "reconciliation_execution_runtime.py"
)


def _source() -> str:
    return Path(MODULE).read_text()


def test_runtime_uses_invocation_boundary() -> None:
    source = _source()

    assert (
        "execute_reconciliation_invocation"
        in source
    )


def test_runtime_projects_inputs_before_execution() -> None:
    source = _source()

    assert (
        "project_reconciliation_node_inputs"
        in source
    )


def test_runtime_does_not_directly_execute_a7() -> None:
    source = _source()

    assert (
        "execute_primitive("
        not in source
    )


def test_runtime_module_keeps_orchestration_only() -> None:
    source = _source()

    assert (
        "PrimitiveExecutionEvidencePackage("
        not in source
    )
