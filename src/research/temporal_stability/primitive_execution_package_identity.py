"""Public deterministic identity boundary for execution evidence packages."""

from __future__ import annotations

import hashlib
import json

from .primitive_execution_audit import PrimitiveExecutionAudit
from .primitive_execution_result import PrimitiveExecutionResult
from .primitive_execution_trace import PrimitiveExecutionTrace
from .primitive_execution_identity import (
    get_execution_carrier_identity,
)


__all__ = (
    "get_execution_package_identity",
)


def get_execution_package_identity(
    *,
    result: PrimitiveExecutionResult,
    audit: PrimitiveExecutionAudit,
    trace: PrimitiveExecutionTrace,
) -> str:
    if type(result) is not PrimitiveExecutionResult:
        raise TypeError(
            "result must be an exact PrimitiveExecutionResult"
        )

    if type(audit) is not PrimitiveExecutionAudit:
        raise TypeError(
            "audit must be an exact PrimitiveExecutionAudit"
        )

    if type(trace) is not PrimitiveExecutionTrace:
        raise TypeError(
            "trace must be an exact PrimitiveExecutionTrace"
        )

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
