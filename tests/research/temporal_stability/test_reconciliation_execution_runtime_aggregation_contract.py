"""Semantic contract for reconciliation runtime receipt aggregation."""

from __future__ import annotations

import importlib

import pytest


RUNTIME_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_runtime"
)
INVOCATION_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_invocation"
)
VERIFIER_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_runtime_verifier"
)


def _sha(char: str) -> str:
    return "sha256:" + char * 64


def _child(invocation_char: str, evidence_char: str):
    module = importlib.import_module(INVOCATION_MODULE)
    invocation_identity = _sha(invocation_char)
    evidence_identity = _sha(evidence_char)

    return module.ReconciliationExecutionReceipt(
        invocation_identity=invocation_identity,
        evidence_identity=evidence_identity,
        receipt_identity=module._identity(
            {
                "invocation_identity": invocation_identity,
                "evidence_identity": evidence_identity,
            }
        ),
    )


def _facts():
    return {
        "plan_identity": _sha("a"),
        "readiness_identity": _sha("b"),
        "executed_node_count": 2,
        "node_execution_packages": (
            _child("c", "d"),
            _child("e", "f"),
        ),
        "output_bindings": (
            ("first", _sha("1")),
            ("second", _sha("2")),
        ),
    }


def _projection(facts: dict[str, object]) -> dict[str, object]:
    return {
        "plan_identity": facts["plan_identity"],
        "readiness_identity": facts["readiness_identity"],
        "executed_node_count": facts["executed_node_count"],
        "node_execution_packages": [
            package.receipt_identity
            for package in facts["node_execution_packages"]
        ],
        "output_bindings": [
            {
                "binding": binding,
                "identity": identity,
            }
            for binding, identity in facts["output_bindings"]
        ],
    }


def _valid_parent():
    module = importlib.import_module(RUNTIME_MODULE)
    facts = _facts()

    return module.ReconciliationExecutionRuntimeReceipt(
        **facts,
        execution_identity=module._identity(_projection(facts)),
    )


def test_valid_canonical_parent_receipt_is_accepted() -> None:
    receipt = _valid_parent()

    assert receipt.executed_node_count == 2


def test_parent_identity_is_sensitive_to_child_receipt_identity() -> None:
    module = importlib.import_module(RUNTIME_MODULE)
    valid = _valid_parent()
    changed_children = (
        _child("0", "9"),
        valid.node_execution_packages[1],
    )

    with pytest.raises(ValueError, match="execution identity mismatch"):
        module.ReconciliationExecutionRuntimeReceipt(
            plan_identity=valid.plan_identity,
            readiness_identity=valid.readiness_identity,
            executed_node_count=valid.executed_node_count,
            node_execution_packages=changed_children,
            output_bindings=valid.output_bindings,
            execution_identity=valid.execution_identity,
        )


@pytest.mark.parametrize(
    "changed_bindings",
    (
        (("changed", _sha("1")), ("second", _sha("2"))),
        (("first", _sha("8")), ("second", _sha("2"))),
    ),
)
def test_parent_identity_is_sensitive_to_output_bindings(
    changed_bindings,
) -> None:
    module = importlib.import_module(RUNTIME_MODULE)
    valid = _valid_parent()

    with pytest.raises(ValueError, match="execution identity mismatch"):
        module.ReconciliationExecutionRuntimeReceipt(
            plan_identity=valid.plan_identity,
            readiness_identity=valid.readiness_identity,
            executed_node_count=valid.executed_node_count,
            node_execution_packages=valid.node_execution_packages,
            output_bindings=changed_bindings,
            execution_identity=valid.execution_identity,
        )


def test_parent_identity_is_order_sensitive() -> None:
    module = importlib.import_module(RUNTIME_MODULE)
    valid = _valid_parent()

    with pytest.raises(ValueError, match="execution identity mismatch"):
        module.ReconciliationExecutionRuntimeReceipt(
            plan_identity=valid.plan_identity,
            readiness_identity=valid.readiness_identity,
            executed_node_count=valid.executed_node_count,
            node_execution_packages=tuple(
                reversed(valid.node_execution_packages)
            ),
            output_bindings=tuple(reversed(valid.output_bindings)),
            execution_identity=valid.execution_identity,
        )


def test_parent_rejects_well_formed_forged_execution_identity() -> None:
    module = importlib.import_module(RUNTIME_MODULE)
    facts = _facts()

    with pytest.raises(ValueError, match="execution identity mismatch"):
        module.ReconciliationExecutionRuntimeReceipt(
            **facts,
            execution_identity=_sha("7"),
        )


def test_verifier_rejects_changed_exact_child_with_stale_parent_identity() -> None:
    runtime = importlib.import_module(RUNTIME_MODULE)
    verifier = importlib.import_module(VERIFIER_MODULE)
    valid = _valid_parent()
    forged = object.__new__(runtime.ReconciliationExecutionRuntimeReceipt)

    for name, value in vars(valid).items():
        object.__setattr__(forged, name, value)
    object.__setattr__(
        forged,
        "node_execution_packages",
        (_child("0", "9"), valid.node_execution_packages[1]),
    )

    with pytest.raises(ValueError, match="execution identity mismatch"):
        verifier.verify_reconciliation_execution_runtime_receipt(forged)
