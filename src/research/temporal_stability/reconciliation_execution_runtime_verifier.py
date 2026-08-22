"""Verifier boundary for reconciliation execution runtime receipts."""

from __future__ import annotations

import hashlib
import json

from .reconciliation_execution_runtime import (
    ReconciliationExecutionRuntimeReceipt,
)

__all__ = (
    "verify_reconciliation_execution_runtime_receipt",
)


def _identity(value: object) -> str:
    encoded = json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _expected_identity(
    receipt: ReconciliationExecutionRuntimeReceipt,
) -> str:
    return _identity(
        {
            "plan_identity": receipt.plan_identity,
            "readiness_identity": receipt.readiness_identity,
            "executed_node_count": receipt.executed_node_count,
            "node_execution_packages": [
                package.receipt_identity
                for package in receipt.node_execution_packages
            ],
            "output_bindings": [
                {
                    "binding": binding,
                    "identity": value,
                }
                for binding, value in receipt.output_bindings
            ],
        }
    )


def verify_reconciliation_execution_runtime_receipt(
    receipt: ReconciliationExecutionRuntimeReceipt,
) -> ReconciliationExecutionRuntimeReceipt:
    if type(receipt) is not ReconciliationExecutionRuntimeReceipt:
        raise TypeError(
            "receipt must be an exact ReconciliationExecutionRuntimeReceipt"
        )

    expected = _expected_identity(receipt)

    if receipt.execution_identity != expected:
        raise ValueError(
            "execution identity mismatch"
        )

    return receipt
