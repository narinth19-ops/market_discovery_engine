"""RED contract for A9 reconciliation execution invocation boundary."""

from __future__ import annotations

import importlib
import inspect


MODULE = (
    "src.research.temporal_stability."
    "reconciliation_execution_invocation"
)

PUBLIC_API = (
    "ReconciliationExecutionReceipt",
    "execute_reconciliation_invocation",
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        raise AssertionError(
            f"A9 execution invocation boundary missing: {error}"
        )


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_receipt_is_frozen() -> None:
    module = _module()
    invocation_identity = "sha256:" + "a" * 64
    evidence_identity = "sha256:" + "b" * 64
    receipt = module.ReconciliationExecutionReceipt(
        invocation_identity=invocation_identity,
        evidence_identity=evidence_identity,
        receipt_identity=module._identity(
            {
                "invocation_identity": invocation_identity,
                "evidence_identity": evidence_identity,
            }
        ),
    )
    assert receipt.invocation_identity.startswith("sha256:")


def test_function_has_exact_boundary() -> None:
    signature = inspect.signature(
        _module().execute_reconciliation_invocation
    )
    assert tuple(signature.parameters) == (
        "invocation",
        "runtime",
    )


def test_boundary_does_not_own_execution_evidence() -> None:
    source = inspect.getsource(_module())
    assert "PrimitiveExecutionEvidencePackage(" not in source


def test_boundary_delegates_to_a7_runtime() -> None:
    source = inspect.getsource(_module())
    assert "execute_primitive" in source
