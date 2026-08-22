"""Invocation bridge from A9 reconciliation into A7 primitive execution."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .primitive_execution_runtime import (
    PrimitiveExecutionRuntime,
    execute_primitive,
)
from .primitive_execution_evidence import PrimitiveExecutionEvidencePackage
from .reconciliation_execution_input_projection import (
    ReconciliationPrimitiveInvocation,
)

__all__ = (
    "ReconciliationExecutionReceipt",
    "execute_reconciliation_invocation",
)

_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _identity(value: object) -> str:
    encoded = json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class ReconciliationExecutionReceipt:
    invocation_identity: str
    evidence_identity: str
    receipt_identity: str

    def __post_init__(self) -> None:
        for name in (
            "invocation_identity",
            "evidence_identity",
            "receipt_identity",
        ):
            value = getattr(self, name)
            if (
                type(value) is not str
                or _IDENTITY.fullmatch(value) is None
            ):
                raise ValueError(
                    f"{name} must be SHA256 identity"
                )

        expected = _identity(
            {
                "invocation_identity": self.invocation_identity,
                "evidence_identity": self.evidence_identity,
            }
        )

        if self.receipt_identity != expected:
            raise ValueError("receipt_identity mismatch")


@dataclass(frozen=True)
class _ReconciliationInvocationExecution:
    receipt: ReconciliationExecutionReceipt
    output: object
    output_identity: str


def _execute_reconciliation_invocation(
    invocation: ReconciliationPrimitiveInvocation,
    runtime: PrimitiveExecutionRuntime,
) -> _ReconciliationInvocationExecution:
    if type(invocation) is not ReconciliationPrimitiveInvocation:
        raise TypeError(
            "invocation must be exact ReconciliationPrimitiveInvocation"
        )
    if type(runtime) is not PrimitiveExecutionRuntime:
        raise TypeError(
            "runtime must be an exact PrimitiveExecutionRuntime"
        )

    evidence = execute_primitive(
        invocation.primitive_id,
        invocation.inputs,
        binding=runtime.binding,
        dispatch=runtime.dispatch,
    )

    if type(evidence) is not PrimitiveExecutionEvidencePackage:
        raise TypeError(
            "A7 runtime returned invalid execution evidence"
        )

    evidence_identity = evidence.package_identity
    receipt = ReconciliationExecutionReceipt(
        invocation_identity=invocation.invocation_identity,
        evidence_identity=evidence_identity,
        receipt_identity=_identity(
            {
                "invocation_identity": (
                    invocation.invocation_identity
                ),
                "evidence_identity": evidence_identity,
            }
        ),
    )

    return _ReconciliationInvocationExecution(
        receipt=receipt,
        output=evidence.result.output,
        output_identity=evidence.trace.output_identity,
    )



def execute_reconciliation_invocation(
    invocation: ReconciliationPrimitiveInvocation,
    runtime: PrimitiveExecutionRuntime,
) -> ReconciliationExecutionReceipt:
    return _execute_reconciliation_invocation(
        invocation,
        runtime,
    ).receipt
