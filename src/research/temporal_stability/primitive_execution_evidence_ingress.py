"""Strict external-byte ingress for A7 execution evidence artifacts."""

from __future__ import annotations

import json
import re

from .primitive_execution_evidence_artifact import (
    PrimitiveExecutionEvidenceArtifact,
)


__all__ = ("import_execution_evidence_artifact",)


_ARTIFACT_VERSION = 1
_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")
_TOP_LEVEL_KEYS = {
    "artifact_version",
    "package_identity",
    "result",
    "audit",
    "trace",
}


def _pairs_without_duplicates(
    pairs: list[tuple[str, object]],
) -> dict[str, object]:
    value: dict[str, object] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("canonical payload contains duplicate keys")
        value[key] = item
    return value


def _ingress_metadata(canonical_payload: bytes) -> tuple[int, str]:
    try:
        decoded = canonical_payload.decode("utf-8", errors="strict")
        payload = json.loads(
            decoded,
            object_pairs_hook=_pairs_without_duplicates,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(
            "canonical_payload must be canonical UTF-8 JSON"
        ) from error
    if type(payload) is not dict:
        raise ValueError("canonical payload must be an exact object")
    if set(payload) != _TOP_LEVEL_KEYS:
        raise ValueError("canonical payload key inventory mismatch")
    artifact_version = payload["artifact_version"]
    package_identity = payload["package_identity"]
    if type(artifact_version) is not int:
        raise TypeError("artifact_version must be an exact int")
    if artifact_version != _ARTIFACT_VERSION:
        raise ValueError("artifact_version must be exactly 1")
    if (
        type(package_identity) is not str
        or _IDENTITY.fullmatch(package_identity) is None
    ):
        raise ValueError(
            "package_identity must be a prefixed SHA-256 identity"
        )
    return artifact_version, package_identity


def import_execution_evidence_artifact(
    canonical_payload: bytes,
    expected_artifact_identity: str,
) -> PrimitiveExecutionEvidenceArtifact:
    if type(canonical_payload) is not bytes:
        raise TypeError("canonical_payload must be exact bytes")
    if type(expected_artifact_identity) is not str:
        raise TypeError("expected_artifact_identity must be an exact str")
    if _IDENTITY.fullmatch(expected_artifact_identity) is None:
        raise ValueError(
            "expected_artifact_identity must be a prefixed SHA-256 identity"
        )
    artifact_version, package_identity = _ingress_metadata(
        canonical_payload
    )
    return PrimitiveExecutionEvidenceArtifact(
        artifact_version=artifact_version,
        package_identity=package_identity,
        canonical_payload=canonical_payload,
        artifact_identity=expected_artifact_identity,
    )
