"""Contract tests for authenticated S15 external-attestation bytes."""

from __future__ import annotations

import base64
from dataclasses import FrozenInstanceError, replace
import hashlib
import json

import pytest
import rfc8785
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


SIGNATURE = (
    "5alyoDPon4RS7NrCTloHKUr3SU1PhYzCv68ie635DuvOPBPgDx5yUpi4URixG+JZrQcoE+idSIU4DNl28zs6Ag=="
)
RECORD_IDENTITY = (
    "sha256:a04f3d2d99ed23950c5ac92e355ccf1f92389dac337ab0815783ea3ffb0f46f7"
)
SIGNATURE_IDENTITY = (
    "sha256:8ad763f0787c8282756e9625655d69ab7a0bf0be195ca7a1525a99e976d24996"
)
PROFILE_IDENTITY = (
    "sha256:9e4dd45293b2bf3e9994d8b195a332d9c1db99788ee5197206b7fb7fa9ee73cf"
)
TRUST_ROOT_IDENTITY = (
    "sha256:9046d4fcf3cd7009177ef5e9416710b022587a809b0ff2ffd96e56eb851c4f33"
)


def _module():
    from src.research.temporal_stability import (
        authenticated_external_attestation_bytes as module,
    )

    return module


def _record(**changes: object) -> dict[str, object]:
    value: dict[str, object] = {
        "attestation_id": "S15-TEST-VECTOR-001",
        "authority_id": "MDE_EXTERNAL_RELEASE_AUTHORITY_V1",
        "child_manifest_sha256": "2" * 64,
        "child_package_identity": "sha256:" + "1" * 64,
        "issued_at_utc": "2026-08-21T00:00:00Z",
        "record_identity": RECORD_IDENTITY,
    }
    value.update(changes)
    return value


def _envelope(
    *,
    record: dict[str, object] | None = None,
    signature: str = SIGNATURE,
    **changes: object,
) -> bytes:
    value: dict[str, object] = {
        "envelope_version": 1,
        "record": _record() if record is None else record,
        "signature": signature,
    }
    value.update(changes)
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def test_owner_signed_s15_envelope_issues_immutable_authenticated_bytes() -> None:
    result = _module().authenticate_external_attestation_bytes(_envelope())

    assert result.profile_identity == PROFILE_IDENTITY
    assert result.trust_root_identity == TRUST_ROOT_IDENTITY
    assert result.source_contract_id == "S15"
    assert result.source_schema_version == 1
    assert result.signature_identity == SIGNATURE_IDENTITY
    assert result.raw_bytes == _envelope()
    assert result.raw_bytes_sha256 == hashlib.sha256(_envelope()).hexdigest()
    assert hashlib.sha256(rfc8785.dumps(_record())).hexdigest() == (
        "7ee837eabc30b2fa46299179eb71b46845c655f744c42d29fbfc3ac3082f5858"
    )
    assert result.authenticated_external_attestation_bytes_identity.startswith(
        "sha256:"
    )
    with pytest.raises(FrozenInstanceError):
        result.source_contract_id = "S14"


def test_record_field_tampering_is_rejected() -> None:
    with pytest.raises(ValueError):
        _module().authenticate_external_attestation_bytes(
            _envelope(record=_record(child_manifest_sha256="3" * 64))
        )


def test_signature_mutation_is_rejected() -> None:
    signature = bytearray(base64.b64decode(SIGNATURE))
    signature[0] ^= 1
    with pytest.raises(ValueError):
        _module().authenticate_external_attestation_bytes(
            _envelope(signature=base64.b64encode(signature).decode("ascii"))
        )


def test_signature_from_other_key_is_rejected() -> None:
    signature = Ed25519PrivateKey.generate().sign(rfc8785.dumps(_record()))
    with pytest.raises(ValueError):
        _module().authenticate_external_attestation_bytes(
            _envelope(signature=base64.b64encode(signature).decode("ascii"))
        )


@pytest.mark.parametrize(
    "signature",
    (
        SIGNATURE.rstrip("="),
        SIGNATURE[:-2] + "-_",
        SIGNATURE[:20] + " " + SIGNATURE[20:],
        base64.b64encode(b"short").decode("ascii"),
    ),
)
def test_noncanonical_or_malformed_base64_is_rejected(signature: str) -> None:
    with pytest.raises(ValueError):
        _module().authenticate_external_attestation_bytes(
            _envelope(signature=signature)
        )


def test_wrong_authority_id_is_rejected() -> None:
    with pytest.raises(ValueError):
        _module().authenticate_external_attestation_bytes(
            _envelope(record=_record(authority_id="OTHER"))
        )


def test_wrong_record_identity_is_rejected_before_authentication() -> None:
    with pytest.raises(ValueError, match="record identity"):
        _module().authenticate_external_attestation_bytes(
            _envelope(record=_record(record_identity="sha256:" + "0" * 64))
        )


def test_duplicate_json_keys_are_rejected_at_every_object_level() -> None:
    envelope_duplicate = (
        b'{"envelope_version":1,"envelope_version":1,"record":{},"signature":"x"}'
    )
    record_text = json.dumps(_record(), separators=(",", ":"))[1:-1]
    record_duplicate = (
        '{"envelope_version":1,"record":{'
        + record_text
        + ',"authority_id":"MDE_EXTERNAL_RELEASE_AUTHORITY_V1"},"signature":"'
        + SIGNATURE
        + '"}'
    ).encode("utf-8")
    for raw_bytes in (envelope_duplicate, record_duplicate):
        with pytest.raises(ValueError, match="duplicate"):
            _module().authenticate_external_attestation_bytes(raw_bytes)


def test_unknown_envelope_and_record_fields_are_rejected() -> None:
    with pytest.raises(ValueError):
        _module().authenticate_external_attestation_bytes(
            _envelope(extra="forbidden")
        )
    with pytest.raises(ValueError):
        _module().authenticate_external_attestation_bytes(
            _envelope(record=_record(extra="forbidden"))
        )


@pytest.mark.parametrize(
    "timestamp",
    (
        "2026-02-30T00:00:00Z",
        "2026-08-21T00:00:60Z",
        "2026-08-21T00:00:00.0Z",
        "2026-08-21T00:00:00+00:00",
    ),
)
def test_invalid_issued_at_utc_is_rejected(timestamp: str) -> None:
    with pytest.raises(ValueError):
        _module().authenticate_external_attestation_bytes(
            _envelope(record=_record(issued_at_utc=timestamp))
        )


@pytest.mark.parametrize(
    "attestation_id",
    (" S15", "S15\u00a0", "S15\u0007", "", "a" * 129),
)
def test_invalid_attestation_id_is_rejected(attestation_id: str) -> None:
    with pytest.raises(ValueError):
        _module().authenticate_external_attestation_bytes(
            _envelope(record=_record(attestation_id=attestation_id))
        )


def test_authenticated_identity_is_deterministic_for_exact_bytes() -> None:
    first = _module().authenticate_external_attestation_bytes(_envelope())
    second = _module().authenticate_external_attestation_bytes(_envelope())
    assert (
        first.authenticated_external_attestation_bytes_identity
        == second.authenticated_external_attestation_bytes_identity
    )


def test_nonbytes_bom_invalid_utf8_and_direct_forgery_fail_closed() -> None:
    module = _module()
    for value in ("not-bytes", b"\xef\xbb\xbf" + _envelope(), b"\xff"):
        with pytest.raises((TypeError, ValueError)):
            module.authenticate_external_attestation_bytes(value)

    issued = module.authenticate_external_attestation_bytes(_envelope())
    with pytest.raises((TypeError, ValueError)):
        replace(issued, signature_identity="sha256:" + "0" * 64)
