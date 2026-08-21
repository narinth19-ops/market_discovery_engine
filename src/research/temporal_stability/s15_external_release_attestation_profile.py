"""Frozen S15 external-release attestation profile authority."""

from __future__ import annotations

import hashlib
import json

__all__ = (
    "AUTHORITY_ID",
    "ENVELOPE_VERSION",
    "PROFILE_CONTRACT_VERSION",
    "PROFILE_ID",
    "PROFILE_IDENTITY",
    "RAW_ED25519_PUBLIC_KEY",
    "SOURCE_CONTRACT_ID",
    "SOURCE_SCHEMA_VERSION",
    "TRUST_ROOT_IDENTITY",
)

PROFILE_CONTRACT_VERSION = 1
PROFILE_ID = "MDE_A1_S15_EXTERNAL_RELEASE_ATTESTATION_PROFILE_V1"
AUTHORITY_MODEL = "EA-1"
AUTHORITY_ID = "MDE_EXTERNAL_RELEASE_AUTHORITY_V1"
SOURCE_CONTRACT_ID = "S15"
SOURCE_SCHEMA_VERSION = 1
SIGNATURE_ALGORITHM = "Ed25519"
ENVELOPE_VERSION = 1
RAW_ED25519_PUBLIC_KEY = bytes.fromhex(
    "74c00cd9c9b138cce239b8d9a1068a229dab00b8b4e3bc0f93d84384c5216631"
)
TRUST_ROOT_IDENTITY = (
    "sha256:9046d4fcf3cd7009177ef5e9416710b022587a809b0ff2ffd96e56eb851c4f33"
)
PROFILE_IDENTITY = (
    "sha256:9e4dd45293b2bf3e9994d8b195a332d9c1db99788ee5197206b7fb7fa9ee73cf"
)


def _sha256_identity(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def _profile_projection() -> dict[str, object]:
    return {
        "profile_contract_version": PROFILE_CONTRACT_VERSION,
        "profile_id": PROFILE_ID,
        "authority_model": AUTHORITY_MODEL,
        "authority_id": AUTHORITY_ID,
        "source_contract_id": SOURCE_CONTRACT_ID,
        "source_schema_version": SOURCE_SCHEMA_VERSION,
        "signature_algorithm": SIGNATURE_ALGORITHM,
        "trust_root_identity": TRUST_ROOT_IDENTITY,
        "envelope_format": "UTF-8 JSON",
        "envelope_version": ENVELOPE_VERSION,
        "envelope_field_policy": "CLOSED",
        "signature_encoding": "RFC4648_BASE64_PADDED",
        "signature_identity_rule": "SHA256_RAW_SIGNATURE_BYTES",
        "signed_payload": "RFC8785_COMPLETE_SEMANTIC_RECORD",
        "record_identity_rule": "SHA256_RFC8785_RECORD_EXCLUDING_RECORD_IDENTITY",
        "semantic_field_policy": "CLOSED",
        "attestation_id_lexical_contract": (
            "UTF8_1_128_NO_EDGE_WHITESPACE_NO_CONTROLS_NO_NORMALIZATION"
        ),
        "issued_at_utc_lexical_contract": "RFC3339_UTC_SECONDS_Z",
        "duplicate_key_policy": "REJECT",
        "correction_policy": "APPEND_ONLY_NEW_SIGNED_RECORD",
        "revocation_policy": "NO_V1_REVOCATION_WITHOUT_SEPARATE_AUTHORITY",
        "applicability_policy": "EXACTLY_ONE_AUTHENTICATED_APPLICABLE_RECORD",
        "key_rotation_policy": "EXPLICIT_OWNER_APPROVED_TRUST_ROOT_TRANSITION_ONLY",
    }


def _canonical_json(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


if _sha256_identity(RAW_ED25519_PUBLIC_KEY) != TRUST_ROOT_IDENTITY:
    raise RuntimeError("S15 trust-root identity does not match the pinned public key")
if _sha256_identity(_canonical_json(_profile_projection())) != PROFILE_IDENTITY:
    raise RuntimeError("S15 profile identity does not match its governance projection")
