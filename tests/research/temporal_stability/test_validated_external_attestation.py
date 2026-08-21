"""Contract tests for validated S15 external-attestation semantic authority."""

from __future__ import annotations

import json
from dataclasses import FrozenInstanceError, replace

import pytest

from src.research.temporal_stability.authenticated_external_attestation_bytes import (
    authenticate_external_attestation_bytes,
)

SIGNATURE = (
    "5alyoDPon4RS7NrCTloHKUr3SU1PhYzCv68ie635DuvOPBPgDx5yUpi4URixG+JZrQcoE+idSIU4DNl28zs6Ag=="
)

RECORD_IDENTITY = (
    "sha256:a04f3d2d99ed23950c5ac92e355ccf1f92389dac337ab0815783ea3ffb0f46f7"
)


def _record() -> dict[str, str]:
    return {
        "attestation_id": "S15-TEST-VECTOR-001",
        "authority_id": "MDE_EXTERNAL_RELEASE_AUTHORITY_V1",
        "child_manifest_sha256": "2" * 64,
        "child_package_identity": "sha256:" + "1" * 64,
        "issued_at_utc": "2026-08-21T00:00:00Z",
        "record_identity": RECORD_IDENTITY,
    }


def _envelope() -> bytes:
    return json.dumps(
        {
            "envelope_version": 1,
            "record": _record(),
            "signature": SIGNATURE,
        },
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _authenticated():
    return authenticate_external_attestation_bytes(_envelope())


def _module():
    from src.research.temporal_stability import validated_external_attestation

    return validated_external_attestation


def test_validated_external_attestation_boundary_exists() -> None:
    module = _module()

    assert hasattr(module, "ValidatedExternalAttestation")
    assert hasattr(module, "validate_external_attestation")


def test_authenticated_s15_bytes_issue_validated_semantic_record() -> None:
    result = _module().validate_external_attestation(_authenticated())

    assert result.source_contract_id == "S15"
    assert result.source_schema_version == 1

    assert result.attestation_id == "S15-TEST-VECTOR-001"
    assert result.authority_id == "MDE_EXTERNAL_RELEASE_AUTHORITY_V1"
    assert result.child_manifest_sha256 == "2" * 64
    assert result.child_package_identity == "sha256:" + "1" * 64
    assert result.record_identity == RECORD_IDENTITY
    assert result.issued_at_utc == "2026-08-21T00:00:00Z"

    assert (
        result.authenticated_external_attestation_bytes_identity
        == _authenticated().authenticated_external_attestation_bytes_identity
    )

    assert result.external_attestation_identity.startswith("sha256:")

    with pytest.raises(FrozenInstanceError):
        result.attestation_id = "changed"


def test_validated_external_attestation_identity_is_deterministic() -> None:
    first = _module().validate_external_attestation(_authenticated())
    second = _module().validate_external_attestation(_authenticated())

    assert first.external_attestation_identity == second.external_attestation_identity


def test_semantic_identity_binds_authenticated_upstream_authority() -> None:
    module = _module()

    first = module.validate_external_attestation(_authenticated())

    authenticated = _authenticated()

    forged = object.__new__(type(authenticated))

    for name, value in authenticated.__dict__.items():
        object.__setattr__(forged, name, value)

    object.__setattr__(
        forged,
        "authenticated_external_attestation_bytes_identity",
        "sha256:" + "0" * 64,
    )

    with pytest.raises((TypeError, ValueError)):
        module.validate_external_attestation(forged)

    assert first.record_identity == RECORD_IDENTITY


def test_wrong_input_type_is_rejected() -> None:
    with pytest.raises(TypeError):
        _module().validate_external_attestation(object())


def test_direct_semantic_carrier_forgery_is_rejected() -> None:
    module = _module()

    validated = module.validate_external_attestation(_authenticated())

    with pytest.raises((TypeError, ValueError)):
        replace(
            validated,
            child_manifest_sha256="3" * 64,
        )
