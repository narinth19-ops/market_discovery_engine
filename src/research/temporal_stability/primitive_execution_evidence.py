"""Immutable assembly boundary for A7 primitive execution evidence."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .primitive_execution_audit import PrimitiveExecutionAudit
from .primitive_execution_result import PrimitiveExecutionResult
from .primitive_execution_trace import (
    PrimitiveExecutionTrace,
)

from .primitive_execution_identity import (
    get_execution_carrier_identity,
    get_execution_output_identity,
)


__all__ = (
    "PrimitiveExecutionEvidencePackage",
)


_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def get_execution_package_identity(
    *,
    result: PrimitiveExecutionResult,
    audit: PrimitiveExecutionAudit,
    trace: PrimitiveExecutionTrace,
) -> str:
    if type(result) is not PrimitiveExecutionResult:
        raise TypeError("result must be an exact PrimitiveExecutionResult")
    if type(audit) is not PrimitiveExecutionAudit:
        raise TypeError("audit must be an exact PrimitiveExecutionAudit")
    if type(trace) is not PrimitiveExecutionTrace:
        raise TypeError("trace must be an exact PrimitiveExecutionTrace")
    preimage = {
        "result_identity": get_execution_carrier_identity(result),
        "audit_identity": get_execution_carrier_identity(audit),
        "trace_identity": trace.trace_identity,
    }
    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class PrimitiveExecutionEvidencePackage:
    result: PrimitiveExecutionResult
    audit: PrimitiveExecutionAudit
    trace: PrimitiveExecutionTrace
    package_identity: str

    def __post_init__(self) -> None:
        if type(self.result) is not PrimitiveExecutionResult:
            raise TypeError("result must be an exact PrimitiveExecutionResult")
        if type(self.audit) is not PrimitiveExecutionAudit:
            raise TypeError("audit must be an exact PrimitiveExecutionAudit")
        if type(self.trace) is not PrimitiveExecutionTrace:
            raise TypeError("trace must be an exact PrimitiveExecutionTrace")
        if (
            type(self.package_identity) is not str
            or _IDENTITY.fullmatch(self.package_identity) is None
        ):
            raise ValueError(
                "package_identity must be a prefixed SHA-256 identity"
            )

        if not (
            self.result.primitive_id
            is self.audit.primitive_id
            is self.trace.primitive_id
        ):
            raise ValueError("evidence primitive identities differ")
        if not (
            self.result.contract_identity
            == self.audit.contract_identity
            == self.trace.contract_identity
        ):
            raise ValueError("evidence contract identities differ")
        if not (
            self.result.dispatch_identity
            == self.audit.dispatch_identity
            == self.trace.dispatch_identity
        ):
            raise ValueError("evidence dispatch identities differ")
        if (
            self.result.registry_authority_identity
            != self.audit.registry_authority_identity
        ):
            raise ValueError("evidence registry authority identities differ")

        result_identity = get_execution_carrier_identity(self.result)
        audit_identity = get_execution_carrier_identity(self.audit)
        output_identity = get_execution_output_identity(
            self.result.primitive_id,
            self.result.output,
        )
        if self.trace.result_identity != result_identity:
            raise ValueError("trace is not bound to result")
        if self.trace.audit_identity != audit_identity:
            raise ValueError("trace is not bound to audit")
        if self.trace.output_identity != output_identity:
            raise ValueError("trace is not bound to result output")

        expected_identity = get_execution_package_identity(
            result=self.result,
            audit=self.audit,
            trace=self.trace,
        )
        if self.package_identity != expected_identity:
            raise ValueError(
                "package_identity does not match evidence assembly"
            )
