from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from src.research.temporal_stability.artifact_attestation import (
    attest_source_artifact,
)
from src.research.temporal_stability.source_authority import (
    SourceAuthorityRequest,
    validate_source_authority,
)
from src.research.temporal_stability.source_contract_registry import (
    get_contract_version,
    get_source_contract,
)


def _digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _attestation():
    return attest_source_artifact(
        source_id="S02",
        artifact_identity=(
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        ),
        expected_sha256=_digest(b"source"),
        authority_type=(
            get_source_contract("S02")
            .authority
            .authority_type
        ),
        contract_version=get_contract_version(),
        source_schema_version=(
            get_source_contract("S02")
            .authority
            .source_schema_version
        ),
        issuer_identity=(
            "sha256:"
            "cccccccccccccccccccccccccccccccc"
            "cccccccccccccccccccccccccccccccc"
        ),
    )


def test_request_requires_artifact_attestation(
    tmp_path: Path,
) -> None:
    artifact = tmp_path / "source.csv"
    artifact.write_bytes(b"source")

    with pytest.raises((TypeError, ValueError)):
        validate_source_authority(
            SourceAuthorityRequest(
                source_id="S02",
                artifact_path=artifact,
                expected_sha256=_digest(b"source"),
                authority_type=(
                    get_source_contract("S02")
                    .authority
                    .authority_type
                ),
                contract_version=get_contract_version(),
            )
        )


def test_rejects_attestation_with_wrong_source_binding(
    tmp_path: Path,
) -> None:
    artifact = tmp_path / "source.csv"
    artifact.write_bytes(b"source")

    attestation = _attestation()

    forged = attestation.__class__(
        source_id="S03",
        artifact_identity=attestation.artifact_identity,
        expected_sha256=attestation.expected_sha256,
        authority_type=attestation.authority_type,
        contract_version=attestation.contract_version,
        source_schema_version=attestation.source_schema_version,
        issuer_identity=attestation.issuer_identity,
        attestation_identity=attestation.attestation_identity,
    )

    with pytest.raises((TypeError, ValueError)):
        validate_source_authority(
            SourceAuthorityRequest(
                source_id=forged.source_id,
                artifact_path=artifact,
                expected_sha256=forged.expected_sha256,
                authority_type=forged.authority_type,
                contract_version=forged.contract_version,
            )
        )


def test_rejects_caller_selected_digest_as_authority(
    tmp_path: Path,
) -> None:
    artifact = tmp_path / "source.csv"
    artifact.write_bytes(b"source")

    with pytest.raises((TypeError, ValueError)):
        validate_source_authority(
            SourceAuthorityRequest(
                source_id="S02",
                artifact_path=artifact,
                expected_sha256=_digest(b"source"),
                authority_type=(
                    get_source_contract("S02")
                    .authority
                    .authority_type
                ),
                contract_version=get_contract_version(),
            )
        )


def test_attestation_digest_mismatch_is_not_authoritative(
    tmp_path: Path,
) -> None:
    artifact = tmp_path / "source.csv"
    artifact.write_bytes(b"changed")

    with pytest.raises((TypeError, ValueError)):
        validate_source_authority(
            SourceAuthorityRequest(
                source_id="S02",
                artifact_path=artifact,
                expected_sha256=_digest(b"source"),
                authority_type=(
                    get_source_contract("S02")
                    .authority
                    .authority_type
                ),
                contract_version=get_contract_version(),
            )
        )


def test_existing_authority_path_cannot_bypass_attestation(
    tmp_path: Path,
) -> None:
    artifact = tmp_path / "source.csv"
    artifact.write_bytes(b"source")

    request = SourceAuthorityRequest(
        source_id="S02",
        artifact_path=artifact,
        expected_sha256=_digest(b"source"),
        authority_type=(
            get_source_contract("S02")
            .authority
            .authority_type
        ),
        contract_version=get_contract_version(),
    )

    with pytest.raises((TypeError, ValueError)):
        validate_source_authority(request)
