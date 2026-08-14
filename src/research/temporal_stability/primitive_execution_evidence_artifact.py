"""Canonical portable representation of A7 execution evidence."""

from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
from enum import Enum
import hashlib
import json
import re

from .primitive_execution_evidence import (
    PrimitiveExecutionEvidencePackage,
)
from .primitive_execution_package_identity import (
    get_execution_package_identity,
)
__all__ = (
    "PrimitiveExecutionEvidenceArtifact",
    "export_execution_evidence",
    "verify_execution_evidence_artifact",
)


_ARTIFACT_VERSION = 1
_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")
_TOP_LEVEL_KEYS = {
    "artifact_version",
    "package_identity",
    "result",
    "audit",
    "trace",
}
_RESULT_KEYS = {
    "primitive_id",
    "output",
    "registry_version",
    "registry_authority_identity",
    "dispatch_identity",
    "contract_identity",
}
_AUDIT_KEYS = {
    "primitive_id",
    "registry_authority_identity",
    "dispatch_identity",
    "contract_identity",
    "input_validation_completed",
    "output_validation_completed",
}
_TRACE_KEYS = {
    "primitive_id",
    "input_identity",
    "output_identity",
    "contract_identity",
    "dispatch_identity",
    "implementation_identity",
    "result_identity",
    "audit_identity",
    "validation_stage_sequence",
    "trace_identity",
}


def _execution_value_projection(value: object) -> dict[str, object]:
    if not is_dataclass(value) or isinstance(value, type):
        raise TypeError("output must be an immutable execution carrier")
    projected_fields: dict[str, object] = {}
    for field in fields(value):
        item = getattr(value, field.name)
        if isinstance(item, Enum):
            projected_fields[field.name] = item.value
        elif type(item) in (str, int, bool) or item is None:
            projected_fields[field.name] = item
        elif type(item) is bytes:
            projected_fields[field.name] = item.hex()
        elif type(item) is tuple:
            projected_fields[field.name] = list(item)
        else:
            raise TypeError("output field cannot be canonically projected")
    return {
        "execution_type": type(value).__name__,
        "fields": projected_fields,
    }


def _payload_projection(
    package: PrimitiveExecutionEvidencePackage,
) -> dict[str, object]:
    if type(package) is not PrimitiveExecutionEvidencePackage:
        raise TypeError(
            "package must be an exact PrimitiveExecutionEvidencePackage"
        )
    expected_package_identity = get_execution_package_identity(
        result=package.result,
        audit=package.audit,
        trace=package.trace,
    )
    if package.package_identity != expected_package_identity:
        raise ValueError("package identity does not match evidence")
    result = package.result
    audit = package.audit
    trace = package.trace
    return {
        "artifact_version": _ARTIFACT_VERSION,
        "package_identity": package.package_identity,
        "result": {
            "primitive_id": result.primitive_id.value,
            "output": _execution_value_projection(result.output),
            "registry_version": result.registry_version,
            "registry_authority_identity": (
                result.registry_authority_identity
            ),
            "dispatch_identity": result.dispatch_identity,
            "contract_identity": result.contract_identity,
        },
        "audit": {
            "primitive_id": audit.primitive_id.value,
            "registry_authority_identity": (
                audit.registry_authority_identity
            ),
            "dispatch_identity": audit.dispatch_identity,
            "contract_identity": audit.contract_identity,
            "input_validation_completed": (
                audit.input_validation_completed
            ),
            "output_validation_completed": (
                audit.output_validation_completed
            ),
        },
        "trace": {
            "primitive_id": trace.primitive_id.value,
            "input_identity": trace.input_identity,
            "output_identity": trace.output_identity,
            "contract_identity": trace.contract_identity,
            "dispatch_identity": trace.dispatch_identity,
            "implementation_identity": trace.implementation_identity,
            "result_identity": trace.result_identity,
            "audit_identity": trace.audit_identity,
            "validation_stage_sequence": list(
                trace.validation_stage_sequence
            ),
            "trace_identity": trace.trace_identity,
        },
    }


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _artifact_identity(
    *,
    artifact_version: int,
    package_identity: str,
    canonical_payload: bytes,
) -> str:
    payload_identity = "sha256:" + hashlib.sha256(
        canonical_payload
    ).hexdigest()
    preimage = {
        "artifact_version": artifact_version,
        "package_identity": package_identity,
        "canonical_payload_sha256": payload_identity,
    }
    return "sha256:" + hashlib.sha256(
        _canonical_bytes(preimage)
    ).hexdigest()


def _pairs_without_duplicates(
    pairs: list[tuple[str, object]],
) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("canonical payload contains duplicate keys")
        result[key] = value
    return result


def _decode_payload(payload: bytes) -> dict[str, object]:
    try:
        decoded = payload.decode("utf-8", errors="strict")
        value = json.loads(
            decoded,
            object_pairs_hook=_pairs_without_duplicates,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("canonical_payload must be canonical UTF-8 JSON") from error
    if type(value) is not dict:
        raise ValueError("canonical payload must be an exact object")
    if _canonical_bytes(value) != payload:
        raise ValueError("canonical_payload is not canonical JSON")
    return value


def _require_payload_schema(payload: dict[str, object]) -> None:
    if set(payload) != _TOP_LEVEL_KEYS:
        raise ValueError("canonical payload key inventory mismatch")
    if payload["artifact_version"] != _ARTIFACT_VERSION:
        raise ValueError("canonical payload artifact version mismatch")
    for name, expected in (
        ("result", _RESULT_KEYS),
        ("audit", _AUDIT_KEYS),
        ("trace", _TRACE_KEYS),
    ):
        value = payload[name]
        if type(value) is not dict or set(value) != expected:
            raise ValueError(f"canonical payload {name} inventory mismatch")
    output = payload["result"]["output"]
    if (
        type(output) is not dict
        or set(output) != {"execution_type", "fields"}
        or type(output["execution_type"]) is not str
        or type(output["fields"]) is not dict
    ):
        raise ValueError("canonical payload output projection is invalid")


@dataclass(frozen=True)
class PrimitiveExecutionEvidenceArtifact:
    artifact_version: int
    package_identity: str
    canonical_payload: bytes
    artifact_identity: str

    def __post_init__(self) -> None:
        if type(self.artifact_version) is not int:
            raise TypeError("artifact_version must be an exact int")
        if self.artifact_version != _ARTIFACT_VERSION:
            raise ValueError("artifact_version must be exactly 1")
        if (
            type(self.package_identity) is not str
            or _IDENTITY.fullmatch(self.package_identity) is None
        ):
            raise ValueError(
                "package_identity must be a prefixed SHA-256 identity"
            )
        if type(self.canonical_payload) is not bytes:
            raise TypeError("canonical_payload must be exact bytes")
        if (
            type(self.artifact_identity) is not str
            or _IDENTITY.fullmatch(self.artifact_identity) is None
        ):
            raise ValueError(
                "artifact_identity must be a prefixed SHA-256 identity"
            )
        payload = _decode_payload(self.canonical_payload)
        _require_payload_schema(payload)
        if payload["package_identity"] != self.package_identity:
            raise ValueError("payload package identity mismatch")
        expected_identity = _artifact_identity(
            artifact_version=self.artifact_version,
            package_identity=self.package_identity,
            canonical_payload=self.canonical_payload,
        )
        if self.artifact_identity != expected_identity:
            raise ValueError("artifact identity mismatch")


def export_execution_evidence(
    package: PrimitiveExecutionEvidencePackage,
) -> PrimitiveExecutionEvidenceArtifact:
    payload = _canonical_bytes(_payload_projection(package))
    identity = _artifact_identity(
        artifact_version=_ARTIFACT_VERSION,
        package_identity=package.package_identity,
        canonical_payload=payload,
    )
    return PrimitiveExecutionEvidenceArtifact(
        artifact_version=_ARTIFACT_VERSION,
        package_identity=package.package_identity,
        canonical_payload=payload,
        artifact_identity=identity,
    )


def verify_execution_evidence_artifact(
    artifact: PrimitiveExecutionEvidenceArtifact,
) -> PrimitiveExecutionEvidenceArtifact:
    if type(artifact) is not PrimitiveExecutionEvidenceArtifact:
        raise TypeError(
            "artifact must be an exact PrimitiveExecutionEvidenceArtifact"
        )
    artifact.__post_init__()
    return artifact
