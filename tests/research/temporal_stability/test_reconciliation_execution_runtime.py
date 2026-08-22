"""RED contract for reconciliation execution runtime boundary."""

from __future__ import annotations

import importlib
import inspect

import pytest


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_runtime"
)

PUBLIC_API = (
    "ReconciliationExecutionRuntimeReceipt",
    "execute_reconciliation_plan",
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"reconciliation execution runtime boundary is missing: {error}"
        )


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_execution_receipt_is_frozen() -> None:
    module = _module()

    receipt_type = module.ReconciliationExecutionRuntimeReceipt

    assert hasattr(receipt_type, "__dataclass_fields__")

    fields = tuple(receipt_type.__dataclass_fields__)
    assert fields == (
        "plan_identity",
        "readiness_identity",
        "executed_node_count",
        "node_execution_packages",
        "output_bindings",
        "execution_identity",
    )


def test_runtime_function_has_exact_public_boundary() -> None:
    module = _module()

    signature = inspect.signature(
        module.execute_reconciliation_plan
    )

    assert tuple(signature.parameters) == (
        "plan",
        "readiness",
        "input_supplies",
        "binding",
        "dispatch",
    )


def test_runtime_does_not_own_primitive_execution_evidence() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "PrimitiveExecutionResult(",
        "PrimitiveExecutionAudit(",
        "PrimitiveExecutionTrace(",
        "PrimitiveExecutionEvidencePackage(",
    )

    assert all(
        token not in source
        for token in forbidden
    )


def test_runtime_delegates_to_a7_execution_boundary() -> None:
    source = inspect.getsource(_module())

    assert "execute_reconciliation_invocation" in source


def test_runtime_does_not_expose_reconciliation_context_input() -> None:
    signature = inspect.signature(
        _module().execute_reconciliation_plan
    )

    assert "reconciliation_context" not in signature.parameters
