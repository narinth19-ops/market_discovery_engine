"""Validated semantic authority for authenticated S15 external attestations."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import re

from .authenticated_external_attestation_bytes import (
    AuthenticatedExternalAttestationBytes,
    authenticate_external_attestation_bytes,
)
from .s15_external_release_attestation_profile import (
    AUTHORITY_ID,
    SOURCE_CONTRACT_ID,
    SOURCE_SCHEMA_VERSION,
)

__all__ = (
    "ValidatedExternalAttestation",
    "validate_external_attestation",
)

_CONTRACT_VERSION = 1
_ISSUANCE_TOKEN = object()
_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")
_RAW_SHA256 = re.compile(r"[0-9a-f]{64}\Z")


def _sha256_identity(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def _canonical_json(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _external_attestation_identity(
    *,
    authenticated_external_attestation_bytes_identity: str,
    record_identity: str,
) -> str:
    return _sha256_identity(
        _canonical_json(
            {
                "validated_external_attestation_contract_version": (
                    _CONTRACT_VERSION
                ),
                "authenticated_external_attestation_bytes_identity": (
                    authenticated_external_attestation_bytes_identity
                ),
                "record_identity": record_identity,
            }
        )
    )


@dataclasses.dataclass(frozen=True)
class ValidatedExternalAttestation:
    validated_external_attestation_contract_version: int

    source_contract_id: str
    source_schema_version: int

    attestation_id: str
    authority_id: str
    child_package_identity: str
    child_manifest_sha256: str
    record_identity: str
    issued_at_utc: str

    authenticated_external_attestation_bytes_identity: str
    external_attestation_identity: str

    _issuance_proof: dataclasses.InitVar[object] = None

    def __post_init__(self, _issuance_proof: object) -> None:
        if _issuance_proof is not _ISSUANCE_TOKEN:
            raise TypeError(
                "validated external attestation is issued-only"
            )

        if self.validated_external_attestation_contract_version != (
            _CONTRACT_VERSION
        ):
            raise ValueError(
                "validated external attestation contract version mismatch"
            )

        if self.source_contract_id != SOURCE_CONTRACT_ID:
            raise ValueError(
                "validated external attestation source contract mismatch"
            )

        if self.source_schema_version != SOURCE_SCHEMA_VERSION:
            raise ValueError(
                "validated external attestation schema version mismatch"
            )

        if self.authority_id != AUTHORITY_ID:
            raise ValueError(
                "validated external attestation authority mismatch"
            )

        if not _RAW_SHA256.fullmatch(self.child_manifest_sha256):
            raise ValueError(
                "invalid validated child manifest SHA-256"
            )

        if not _SHA256.fullmatch(self.child_package_identity):
            raise ValueError(
                "invalid validated child package identity"
            )

        if not _SHA256.fullmatch(self.record_identity):
            raise ValueError(
                "invalid validated record identity"
            )

        if not _SHA256.fullmatch(
            self.authenticated_external_attestation_bytes_identity
        ):
            raise ValueError(
                "invalid authenticated external attestation bytes identity"
            )

        if not _SHA256.fullmatch(self.external_attestation_identity):
            raise ValueError(
                "invalid external attestation identity"
            )

        expected_identity = _external_attestation_identity(
            authenticated_external_attestation_bytes_identity=(
                self.authenticated_external_attestation_bytes_identity
            ),
            record_identity=self.record_identity,
        )

        if self.external_attestation_identity != expected_identity:
            raise ValueError(
                "external attestation identity mismatch"
            )


def validate_external_attestation(
    authenticated: AuthenticatedExternalAttestationBytes,
) -> ValidatedExternalAttestation:
    if not isinstance(
        authenticated,
        AuthenticatedExternalAttestationBytes,
    ):
        raise TypeError(
            "authenticated must be AuthenticatedExternalAttestationBytes"
        )

    # Re-establish that the supplied upstream carrier still corresponds to
    # the exact authenticated bytes from which it claims provenance.
    #
    # This is not a second semantic authority.  The authentication boundary
    # remains the sole issuer; this comparison prevents a forged/mutated
    # in-memory carrier from laundering altered authority fields downstream.
    canonical_authenticated = authenticate_external_attestation_bytes(
        authenticated.raw_bytes
    )

    if canonical_authenticated != authenticated:
        raise ValueError(
            "authenticated external attestation authority mismatch"
        )

    envelope = json.loads(
        authenticated.raw_bytes.decode("utf-8")
    )
    record = envelope["record"]

    attestation_id = record["attestation_id"]
    authority_id = record["authority_id"]
    child_package_identity = record["child_package_identity"]
    child_manifest_sha256 = record["child_manifest_sha256"]
    record_identity = record["record_identity"]
    issued_at_utc = record["issued_at_utc"]

    external_attestation_identity = _external_attestation_identity(
        authenticated_external_attestation_bytes_identity=(
            authenticated.authenticated_external_attestation_bytes_identity
        ),
        record_identity=record_identity,
    )

    return ValidatedExternalAttestation(
        validated_external_attestation_contract_version=(
            _CONTRACT_VERSION
        ),
        source_contract_id=SOURCE_CONTRACT_ID,
        source_schema_version=SOURCE_SCHEMA_VERSION,
        attestation_id=attestation_id,
        authority_id=authority_id,
        child_package_identity=child_package_identity,
        child_manifest_sha256=child_manifest_sha256,
        record_identity=record_identity,
        issued_at_utc=issued_at_utc,
        authenticated_external_attestation_bytes_identity=(
            authenticated.authenticated_external_attestation_bytes_identity
        ),
        external_attestation_identity=external_attestation_identity,
        _issuance_proof=_ISSUANCE_TOKEN,
    )
