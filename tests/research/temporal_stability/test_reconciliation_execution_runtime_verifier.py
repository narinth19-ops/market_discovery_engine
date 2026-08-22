"""RED contract for reconciliation execution runtime receipt verifier."""

from __future__ import annotations

import importlib
import inspect

import pytest


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_runtime_verifier"
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"reconciliation execution runtime verifier missing: {error}"
        )


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == (
        "verify_reconciliation_execution_runtime_receipt",
    )


def test_verifier_has_exact_boundary() -> None:
    module = _module()

    signature = inspect.signature(
        module.verify_reconciliation_execution_runtime_receipt
    )

    assert tuple(signature.parameters) == (
        "receipt",
    )


def test_verifier_does_not_execute_runtime() -> None:
    source = inspect.getsource(_module())

    forbidden = (
        "execute_reconciliation_plan(",
        "execute_reconciliation_invocation(",
    )

    assert all(
        token not in source
        for token in forbidden
    )


def test_verifier_rejects_non_runtime_receipt() -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.verify_reconciliation_execution_runtime_receipt(
            object()
        )


def test_verifier_rejects_forged_execution_identity() -> None:
    module = _module()

    receipt = object.__new__(
        module.ReconciliationExecutionRuntimeReceipt
    )

    object.__setattr__(
        receipt,
        "plan_identity",
        "sha256:" + "a" * 64,
    )
    object.__setattr__(
        receipt,
        "readiness_identity",
        "sha256:" + "b" * 64,
    )
    object.__setattr__(
        receipt,
        "executed_node_count",
        0,
    )
    object.__setattr__(
        receipt,
        "node_execution_packages",
        (),
    )
    object.__setattr__(
        receipt,
        "output_bindings",
        (),
    )
    object.__setattr__(
        receipt,
        "execution_identity",
        "sha256:" + "f" * 64,
    )

    with pytest.raises(ValueError):
        module.verify_reconciliation_execution_runtime_receipt(
            receipt
        )


def test_verifier_rejects_forged_child_receipt_identity() -> None:
    module = _module()

    receipt = object.__new__(
        module.ReconciliationExecutionRuntimeReceipt
    )

    object.__setattr__(
        receipt,
        "plan_identity",
        "sha256:" + "a" * 64,
    )
    object.__setattr__(
        receipt,
        "readiness_identity",
        "sha256:" + "b" * 64,
    )
    object.__setattr__(
        receipt,
        "executed_node_count",
        1,
    )
    object.__setattr__(
        receipt,
        "node_execution_packages",
        (
            object(),
        ),
    )
    object.__setattr__(
        receipt,
        "output_bindings",
        (),
    )
    object.__setattr__(
        receipt,
        "execution_identity",
        "sha256:" + "c" * 64,
    )

    with pytest.raises(Exception):
        module.verify_reconciliation_execution_runtime_receipt(
            receipt
        )


def test_verifier_rejects_forged_output_bindings() -> None:
    module = _module()

    receipt = object.__new__(
        module.ReconciliationExecutionRuntimeReceipt
    )

    object.__setattr__(
        receipt,
        "plan_identity",
        "sha256:" + "a" * 64,
    )
    object.__setattr__(
        receipt,
        "readiness_identity",
        "sha256:" + "b" * 64,
    )
    object.__setattr__(
        receipt,
        "executed_node_count",
        0,
    )
    object.__setattr__(
        receipt,
        "node_execution_packages",
        (),
    )
    object.__setattr__(
        receipt,
        "output_bindings",
        (
            ("forged", "value"),
        ),
    )
    object.__setattr__(
        receipt,
        "execution_identity",
        "sha256:" + "c" * 64,
    )

    with pytest.raises(ValueError):
        module.verify_reconciliation_execution_runtime_receipt(
            receipt
        )
