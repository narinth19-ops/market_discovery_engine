"""Independent nested-chain verification for A7 evidence artifacts."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .primitive_execution_contract import (
    EXECUTION_VALIDATION_STAGE_SEQUENCE,
)
from .primitive_execution_result import (
    PrimitiveExecutionResult,
)
from .primitive_execution_audit import (
    PrimitiveExecutionAudit,
)
from .primitive_execution_trace import (
    PrimitiveExecutionTrace,
)
from .primitive_execution_evidence_artifact import (
    PrimitiveExecutionEvidenceArtifact,
    verify_execution_evidence_artifact,
)
from .primitive_contract_domain import PrimitiveId
from .primitive_execution_identity import (
    get_execution_carrier_identity,
    get_execution_output_identity,
    get_execution_trace_identity,
)
from .primitive_execution_package_identity import (
    get_execution_package_identity,
)


__all__ = (
    "PrimitiveExecutionEvidenceVerification",
    "verify_execution_evidence",
)


_ARTIFACT_VERSION = 1
_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _identity(value: object) -> str:
    return "sha256:" + hashlib.sha256(_canonical_bytes(value)).hexdigest()



def _reconstruct_result(
    result: dict[str, object],
) -> PrimitiveExecutionResult:
    from .execution_values import IntegerValue

    output = result["output"]

    if (
        output["execution_type"] != "IntegerValue"
        or set(output["fields"]) != {"value"}
    ):
        raise ValueError(
            "unsupported execution value projection"
        )

    return PrimitiveExecutionResult(
        primitive_id=PrimitiveId(result["primitive_id"]),
        output=IntegerValue(
            output["fields"]["value"]
        ),
        registry_version=result["registry_version"],
        registry_authority_identity=(
            result["registry_authority_identity"]
        ),
        dispatch_identity=result["dispatch_identity"],
        contract_identity=result["contract_identity"],
    )


def _reconstruct_audit(
    audit: dict[str, object],
) -> PrimitiveExecutionAudit:
    return PrimitiveExecutionAudit(
        primitive_id=PrimitiveId(audit["primitive_id"]),
        registry_authority_identity=(
            audit["registry_authority_identity"]
        ),
        dispatch_identity=audit["dispatch_identity"],
        contract_identity=audit["contract_identity"],
        input_validation_completed=(
            audit["input_validation_completed"]
        ),
        output_validation_completed=(
            audit["output_validation_completed"]
        ),
    )


def _reconstruct_trace(
    trace: dict[str, object],
) -> PrimitiveExecutionTrace:
    return PrimitiveExecutionTrace(
        primitive_id=PrimitiveId(trace["primitive_id"]),
        input_identity=trace["input_identity"],
        output_identity=trace["output_identity"],
        contract_identity=trace["contract_identity"],
        dispatch_identity=trace["dispatch_identity"],
        implementation_identity=(
            trace["implementation_identity"]
        ),
        result_identity=trace["result_identity"],
        audit_identity=trace["audit_identity"],
        validation_stage_sequence=tuple(
            trace["validation_stage_sequence"]
        ),
        trace_identity=trace["trace_identity"],
    )


def _computed_trace_identity(trace: dict[str, object]) -> str:
    return get_execution_trace_identity(
        primitive_id=PrimitiveId(trace["primitive_id"]),
        input_identity=trace["input_identity"],
        output_identity=trace["output_identity"],
        contract_identity=trace["contract_identity"],
        dispatch_identity=trace["dispatch_identity"],
        implementation_identity=trace["implementation_identity"],
        result_identity=trace["result_identity"],
        audit_identity=trace["audit_identity"],
        validation_stage_sequence=tuple(
            trace["validation_stage_sequence"]
        ),
    )


def _computed_package_identity(
    *,
    result_identity: str,
    audit_identity: str,
    trace_identity: str,
) -> str:
    return _identity(
        {
            "result_identity": result_identity,
            "audit_identity": audit_identity,
            "trace_identity": trace_identity,
        }
    )


def _verification_identity(
    *,
    artifact_version: int,
    artifact_identity: str,
    package_identity: str,
    result_identity: str,
    audit_identity: str,
    trace_identity: str,
) -> str:
    return _identity(
        {
            "artifact_version": artifact_version,
            "artifact_identity": artifact_identity,
            "package_identity": package_identity,
            "result_identity": result_identity,
            "audit_identity": audit_identity,
            "trace_identity": trace_identity,
        }
    )


@dataclass(frozen=True)
class PrimitiveExecutionEvidenceVerification:
    artifact_version: int
    artifact_identity: str
    package_identity: str
    result_identity: str
    audit_identity: str
    trace_identity: str
    verification_identity: str

    def __post_init__(self) -> None:
        if (
            type(self.artifact_version) is not int
            or self.artifact_version != _ARTIFACT_VERSION
        ):
            raise ValueError("artifact_version must be exactly 1")
        for name in (
            "artifact_identity",
            "package_identity",
            "result_identity",
            "audit_identity",
            "trace_identity",
            "verification_identity",
        ):
            value = getattr(self, name)
            if type(value) is not str or _IDENTITY.fullmatch(value) is None:
                raise ValueError(f"{name} must be a prefixed SHA-256 identity")
        expected = _verification_identity(
            artifact_version=self.artifact_version,
            artifact_identity=self.artifact_identity,
            package_identity=self.package_identity,
            result_identity=self.result_identity,
            audit_identity=self.audit_identity,
            trace_identity=self.trace_identity,
        )
        if self.verification_identity != expected:
            raise ValueError("verification identity mismatch")


def verify_execution_evidence(
    artifact: PrimitiveExecutionEvidenceArtifact,
) -> PrimitiveExecutionEvidenceVerification:
    if type(artifact) is not PrimitiveExecutionEvidenceArtifact:
        raise TypeError(
            "artifact must be an exact PrimitiveExecutionEvidenceArtifact"
        )
    verify_execution_evidence_artifact(artifact)
    payload = json.loads(artifact.canonical_payload)
    result = payload["result"]
    audit = payload["audit"]
    trace = payload["trace"]

    if not (
        result["primitive_id"]
        == audit["primitive_id"]
        == trace["primitive_id"]
    ):
        raise ValueError("primitive identities differ")
    if not (
        result["contract_identity"]
        == audit["contract_identity"]
        == trace["contract_identity"]
    ):
        raise ValueError("contract identities differ")
    if not (
        result["dispatch_identity"]
        == audit["dispatch_identity"]
        == trace["dispatch_identity"]
    ):
        raise ValueError("dispatch identities differ")
    if (
        result["registry_authority_identity"]
        != audit["registry_authority_identity"]
    ):
        raise ValueError("registry authority identities differ")

    reconstructed_result = _reconstruct_result(result)
    reconstructed_audit = _reconstruct_audit(audit)

    result_identity = get_execution_carrier_identity(
        reconstructed_result
    )
    audit_identity = get_execution_carrier_identity(
        reconstructed_audit
    )
    output_identity = get_execution_output_identity(
        reconstructed_result.primitive_id,
        reconstructed_result.output,
    )

    if trace["result_identity"] != result_identity:
        raise ValueError("trace result identity mismatch")
    if trace["audit_identity"] != audit_identity:
        raise ValueError("trace audit identity mismatch")
    if trace["output_identity"] != output_identity:
        raise ValueError("trace output identity mismatch")
    if tuple(trace["validation_stage_sequence"]) != EXECUTION_VALIDATION_STAGE_SEQUENCE:
        raise ValueError("validation stage sequence mismatch")
    trace_identity = _computed_trace_identity(trace)
    if trace["trace_identity"] != trace_identity:
        raise ValueError("trace identity mismatch")
    package_identity = _computed_package_identity(
        result_identity=result_identity,
        audit_identity=audit_identity,
        trace_identity=trace_identity,
    )
    if not (
        package_identity
        == payload["package_identity"]
        == artifact.package_identity
    ):
        raise ValueError("package identity mismatch")

    facts = {
        "artifact_version": artifact.artifact_version,
        "artifact_identity": artifact.artifact_identity,
        "package_identity": package_identity,
        "result_identity": result_identity,
        "audit_identity": audit_identity,
        "trace_identity": trace_identity,
    }
    return PrimitiveExecutionEvidenceVerification(
        **facts,
        verification_identity=_verification_identity(**facts),
    )
