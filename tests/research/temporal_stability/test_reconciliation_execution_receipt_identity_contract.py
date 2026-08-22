"""RED contract for reconciliation execution receipt identity binding."""

from __future__ import annotations

import importlib

import pytest


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_invocation"
)


def _module():
    return importlib.import_module(MODULE)


def _sha(char: str) -> str:
    return "sha256:" + char * 64


def test_receipt_identity_is_bound_to_invocation_and_evidence_identity() -> None:
    module = _module()

    invocation_identity = _sha("a")
    evidence_identity = _sha("b")

    expected = module._identity(
        {
            "invocation_identity": invocation_identity,
            "evidence_identity": evidence_identity,
        }
    )

    receipt = module.ReconciliationExecutionReceipt(
        invocation_identity=invocation_identity,
        evidence_identity=evidence_identity,
        receipt_identity=expected,
    )

    assert receipt.receipt_identity == expected


@pytest.mark.parametrize(
    ("field_name", "replacement"),
    (
        ("invocation_identity", _sha("c")),
        ("evidence_identity", _sha("d")),
    ),
)
def test_receipt_rejects_identity_valid_but_semantically_forged_members(
    field_name: str,
    replacement: str,
) -> None:
    module = _module()

    invocation_identity = _sha("a")
    evidence_identity = _sha("b")

    receipt_identity = module._identity(
        {
            "invocation_identity": invocation_identity,
            "evidence_identity": evidence_identity,
        }
    )

    values = {
        "invocation_identity": invocation_identity,
        "evidence_identity": evidence_identity,
        "receipt_identity": receipt_identity,
    }
    values[field_name] = replacement

    with pytest.raises(
        ValueError,
        match="receipt_identity mismatch",
    ):
        module.ReconciliationExecutionReceipt(**values)


def test_receipt_rejects_forged_well_formed_receipt_identity() -> None:
    module = _module()

    with pytest.raises(
        ValueError,
        match="receipt_identity mismatch",
    ):
        module.ReconciliationExecutionReceipt(
            invocation_identity=_sha("a"),
            evidence_identity=_sha("b"),
            receipt_identity=_sha("f"),
        )
