"""RED contract for reconciliation runtime receipt ownership."""

from __future__ import annotations

import importlib
import inspect


RUNTIME_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_runtime"
)

INVOCATION_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_invocation"
)


def test_runtime_receipt_owns_invocation_receipts_not_primitive_packages() -> None:
    module = importlib.import_module(RUNTIME_MODULE)

    receipt = module.ReconciliationExecutionRuntimeReceipt

    field = receipt.__dataclass_fields__[
        "node_execution_packages"
    ]

    annotation = str(field.type)

    assert (
        "ReconciliationExecutionReceipt"
        in annotation
    )

    assert (
        "PrimitiveExecutionEvidencePackage"
        not in annotation
    )


def test_runtime_module_does_not_construct_invocation_receipts() -> None:
    source = inspect.getsource(
        importlib.import_module(RUNTIME_MODULE)
    )

    assert (
        "ReconciliationExecutionReceipt("
        not in source
    )


def test_invocation_module_owns_execution_receipt() -> None:
    source = inspect.getsource(
        importlib.import_module(INVOCATION_MODULE)
    )

    assert (
        "class ReconciliationExecutionReceipt"
        in source
    )
