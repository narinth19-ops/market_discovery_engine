"""RED contract for A9 receipt ownership boundaries."""

from __future__ import annotations

import importlib


INVOCATION_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_invocation"
)

RUNTIME_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_runtime"
)


def test_invocation_owns_reconciliation_execution_receipt() -> None:
    module = importlib.import_module(
        INVOCATION_MODULE
    )

    assert hasattr(
        module,
        "ReconciliationExecutionReceipt",
    )


def test_runtime_does_not_define_duplicate_receipt() -> None:
    module = importlib.import_module(
        RUNTIME_MODULE
    )

    assert not hasattr(
        module,
        "ReconciliationExecutionReceipt",
    )
