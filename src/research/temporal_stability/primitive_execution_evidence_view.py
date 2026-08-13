"""Trusted immutable consumption view for verified A7 evidence."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .primitive_contract_domain import PrimitiveId
from .primitive_execution_evidence_artifact import (
    PrimitiveExecutionEvidenceArtifact,
)
from .primitive_execution_evidence_verifier import (
    PrimitiveExecutionEvidenceVerification,
    verify_execution_evidence,
)


__all__ = (
    "PrimitiveExecutionEvidenceView",
    "consume_verified_execution_evidence",
)


_ARTIFACT_VERSION = 1
_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")
_STAGES = (
    "BINDING_VALIDATED",
    "DISPATCH_VALIDATED",
    "CONTRACT_RESOLVED",
    "INPUT_VALIDATED",
    "IMPLEMENTATION_RESOLVED",
    "HANDLER_EXECUTED",
    "OUTPUT_VALIDATED",
    "RESULT_CREATED",
    "AUDIT_CREATED",
)


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _view_identity(
    *,
    artifact_version: int,
    primitive_id: PrimitiveId,
    artifact_identity: str,
    package_identity: str,
    result_identity: str,
    audit_identity: str,
    trace_identity: str,
    verification_identity: str,
    registry_authority_identity: str,
    contract_identity: str,
    dispatch_identity: str,
    implementation_identity: str,
    input_identity: str,
    output_identity: str,
    validation_stage_sequence: tuple[str, ...],
) -> str:
    projection = {
        "artifact_version": artifact_version,
        "primitive_id": primitive_id.value,
        "artifact_identity": artifact_identity,
        "package_identity": package_identity,
        "result_identity": result_identity,
        "audit_identity": audit_identity,
        "trace_identity": trace_identity,
        "verification_identity": verification_identity,
        "registry_authority_identity": registry_authority_identity,
        "contract_identity": contract_identity,
        "dispatch_identity": dispatch_identity,
        "implementation_identity": implementation_identity,
        "input_identity": input_identity,
        "output_identity": output_identity,
        "validation_stage_sequence": list(validation_stage_sequence),
    }
    return "sha256:" + hashlib.sha256(
        _canonical_bytes(projection)
    ).hexdigest()


@dataclass(frozen=True)
class PrimitiveExecutionEvidenceView:
    artifact_version: int
    primitive_id: PrimitiveId
    artifact_identity: str
    package_identity: str
    result_identity: str
    audit_identity: str
    trace_identity: str
    verification_identity: str
    registry_authority_identity: str
    contract_identity: str
    dispatch_identity: str
    implementation_identity: str
    input_identity: str
    output_identity: str
    validation_stage_sequence: tuple[str, ...]
    view_identity: str

    def __post_init__(self) -> None:
        if type(self.artifact_version) is not int:
            raise TypeError("artifact_version must be an exact int")
        if self.artifact_version != _ARTIFACT_VERSION:
            raise ValueError("artifact_version must be exactly 1")
        if type(self.primitive_id) is not PrimitiveId:
            raise TypeError("primitive_id must be an exact PrimitiveId")
        for name in (
            "artifact_identity",
            "package_identity",
            "result_identity",
            "audit_identity",
            "trace_identity",
            "verification_identity",
            "registry_authority_identity",
            "contract_identity",
            "dispatch_identity",
            "implementation_identity",
            "input_identity",
            "output_identity",
            "view_identity",
        ):
            value = getattr(self, name)
            if type(value) is not str or _IDENTITY.fullmatch(value) is None:
                raise ValueError(f"{name} must be a prefixed SHA-256 identity")
        if type(self.validation_stage_sequence) is not tuple:
            raise TypeError("validation_stage_sequence must be an exact tuple")
        if self.validation_stage_sequence != _STAGES:
            raise ValueError("validation_stage_sequence is not canonical")
        expected = _view_identity(
            artifact_version=self.artifact_version,
            primitive_id=self.primitive_id,
            artifact_identity=self.artifact_identity,
            package_identity=self.package_identity,
            result_identity=self.result_identity,
            audit_identity=self.audit_identity,
            trace_identity=self.trace_identity,
            verification_identity=self.verification_identity,
            registry_authority_identity=(
                self.registry_authority_identity
            ),
            contract_identity=self.contract_identity,
            dispatch_identity=self.dispatch_identity,
            implementation_identity=self.implementation_identity,
            input_identity=self.input_identity,
            output_identity=self.output_identity,
            validation_stage_sequence=self.validation_stage_sequence,
        )
        if self.view_identity != expected:
            raise ValueError("view identity mismatch")


def consume_verified_execution_evidence(
    artifact: PrimitiveExecutionEvidenceArtifact,
    verification: PrimitiveExecutionEvidenceVerification,
) -> PrimitiveExecutionEvidenceView:
    if type(artifact) is not PrimitiveExecutionEvidenceArtifact:
        raise TypeError(
            "artifact must be an exact PrimitiveExecutionEvidenceArtifact"
        )
    if type(verification) is not PrimitiveExecutionEvidenceVerification:
        raise TypeError(
            "verification must be an exact "
            "PrimitiveExecutionEvidenceVerification"
        )
    computed = verify_execution_evidence(artifact)
    if verification != computed:
        raise ValueError("verification receipt does not match artifact")

    payload = json.loads(artifact.canonical_payload)
    result = payload["result"]
    trace = payload["trace"]
    try:
        primitive_id = PrimitiveId(result["primitive_id"])
    except (TypeError, ValueError) as error:
        raise ValueError("verified primitive_id is unsupported") from error

    facts = {
        "artifact_version": artifact.artifact_version,
        "primitive_id": primitive_id,
        "artifact_identity": artifact.artifact_identity,
        "package_identity": verification.package_identity,
        "result_identity": verification.result_identity,
        "audit_identity": verification.audit_identity,
        "trace_identity": verification.trace_identity,
        "verification_identity": verification.verification_identity,
        "registry_authority_identity": result[
            "registry_authority_identity"
        ],
        "contract_identity": result["contract_identity"],
        "dispatch_identity": result["dispatch_identity"],
        "implementation_identity": trace["implementation_identity"],
        "input_identity": trace["input_identity"],
        "output_identity": trace["output_identity"],
        "validation_stage_sequence": tuple(
            trace["validation_stage_sequence"]
        ),
    }
    return PrimitiveExecutionEvidenceView(
        **facts,
        view_identity=_view_identity(**facts),
    )
