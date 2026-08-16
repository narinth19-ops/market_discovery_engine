"""Immutable source artifact attestation boundary."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


__all__ = (
    "ArtifactAttestedSource",
    "attest_source_artifact",
)


_SHA256_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")
_RAW_SHA256 = re.compile(r"[0-9a-f]{64}\Z")


@dataclass(frozen=True)
class ArtifactAttestedSource:
    source_id: str
    artifact_identity: str
    expected_sha256: str
    authority_type: str
    contract_version: int
    source_schema_version: int
    issuer_identity: str
    attestation_identity: str


def _identity(
    *,
    source_id: str,
    artifact_identity: str,
    expected_sha256: str,
    authority_type: str,
    contract_version: int,
    source_schema_version: int,
    issuer_identity: str,
) -> str:
    preimage = {
        "artifact_identity": artifact_identity,
        "authority_type": authority_type,
        "contract_version": contract_version,
        "expected_sha256": expected_sha256,
        "issuer_identity": issuer_identity,
        "source_id": source_id,
        "source_schema_version": source_schema_version,
    }

    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def attest_source_artifact(
    source_id: str,
    artifact_identity: str,
    expected_sha256: str,
    authority_type: str,
    contract_version: int,
    source_schema_version: int,
    issuer_identity: str,
) -> ArtifactAttestedSource:
    if type(source_id) is not str or not source_id:
        raise ValueError("source_id must be non-empty")

    if (
        type(artifact_identity) is not str
        or _SHA256_IDENTITY.fullmatch(artifact_identity) is None
    ):
        raise ValueError(
            "artifact_identity must be canonical SHA-256 identity"
        )

    if (
        type(expected_sha256) is not str
        or _RAW_SHA256.fullmatch(expected_sha256) is None
    ):
        raise ValueError(
            "expected_sha256 must be raw SHA-256"
        )

    if type(authority_type) is not str or not authority_type:
        raise ValueError(
            "authority_type must be non-empty"
        )

    if type(contract_version) is not int or contract_version < 1:
        raise ValueError(
            "contract_version must be positive integer"
        )

    if (
        type(source_schema_version) is not int
        or source_schema_version < 1
    ):
        raise ValueError(
            "source_schema_version must be positive integer"
        )

    if (
        type(issuer_identity) is not str
        or _SHA256_IDENTITY.fullmatch(issuer_identity) is None
    ):
        raise ValueError(
            "issuer_identity must be canonical SHA-256 identity"
        )

    return ArtifactAttestedSource(
        source_id=source_id,
        artifact_identity=artifact_identity,
        expected_sha256=expected_sha256,
        authority_type=authority_type,
        contract_version=contract_version,
        source_schema_version=source_schema_version,
        issuer_identity=issuer_identity,
        attestation_identity=_identity(
            source_id=source_id,
            artifact_identity=artifact_identity,
            expected_sha256=expected_sha256,
            authority_type=authority_type,
            contract_version=contract_version,
            source_schema_version=source_schema_version,
            issuer_identity=issuer_identity,
        ),
    )
