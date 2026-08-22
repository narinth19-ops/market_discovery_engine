"""RED contract for reconciliation execution runtime identity."""

from __future__ import annotations

import inspect
import importlib


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_runtime"
)


def _module():
    return importlib.import_module(MODULE)


def test_runtime_receipt_identity_is_owned_by_runtime_boundary() -> None:
    module = _module()

    source = inspect.getsource(
        module.execute_reconciliation_plan
    )

    assert "_identity(facts)" in source


def test_runtime_receipt_identity_is_part_of_receipt_contract() -> None:
    module = _module()

    fields = tuple(
        module.ReconciliationExecutionRuntimeReceipt
        .__dataclass_fields__
    )

    assert "execution_identity" in fields
