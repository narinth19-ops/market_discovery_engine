"""Authenticate exact S15 envelope bytes under the frozen Profile V1 trust root."""

from __future__ import annotations

import base64
import binascii
import dataclasses
import datetime as dt
import hashlib
import json
import re

import rfc8785
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from .s15_external_release_attestation_profile import (
    AUTHORITY_ID,
    ENVELOPE_VERSION,
    PROFILE_IDENTITY,
    RAW_ED25519_PUBLIC_KEY,
    SOURCE_CONTRACT_ID,
    SOURCE_SCHEMA_VERSION,
    TRUST_ROOT_IDENTITY,
)

__all__ = (
    "AuthenticatedExternalAttestationBytes",
    "authenticate_external_attestation_bytes",
)

_CONTRACT_VERSION = 1
_ISSUANCE_TOKEN = object()
_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")
_RAW_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_UTC_SECONDS = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z\Z"
)
_ENVELOPE_FIELDS = frozenset(("envelope_version", "record", "signature"))
_RECORD_FIELDS = frozenset(
    (
        "attestation_id",
        "authority_id",
        "child_package_identity",
        "child_manifest_sha256",
        "record_identity",
        "issued_at_utc",
    )
)
_EDGE_WHITESPACE = frozenset(
    tuple(range(0x2000, 0x200B))
    + (0x0009, 0x000A, 0x000B, 0x000C, 0x000D, 0x0020, 0x0085, 0x00A0,
       0x1680, 0x2028, 0x2029, 0x202F, 0x205F, 0x3000)
)


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _sha256_identity(value: bytes) -> str:
    return "sha256:" + _sha256(value)


def _canonical_json(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _identity_projection(
    raw_bytes_sha256: str, signature_identity: str
) -> dict[str, object]:
    return {
        "authenticated_external_attestation_bytes_contract_version": _CONTRACT_VERSION,
        "profile_identity": PROFILE_IDENTITY,
        "source_contract_id": SOURCE_CONTRACT_ID,
        "source_schema_version": SOURCE_SCHEMA_VERSION,
        "raw_bytes_sha256": raw_bytes_sha256,
        "trust_root_identity": TRUST_ROOT_IDENTITY,
        "signature_identity": signature_identity,
    }


def _authenticated_identity(raw_bytes_sha256: str, signature_identity: str) -> str:
    return _sha256_identity(
        _canonical_json(_identity_projection(raw_bytes_sha256, signature_identity))
    )


@dataclasses.dataclass(frozen=True)
class AuthenticatedExternalAttestationBytes:
    authenticated_external_attestation_bytes_contract_version: int
    profile_identity: str
    source_contract_id: str
    source_schema_version: int
    raw_bytes: bytes
    raw_bytes_sha256: str
    trust_root_identity: str
    signature_identity: str
    authenticated_external_attestation_bytes_identity: str
    _issuance_proof: dataclasses.InitVar[object] = None

    def __post_init__(self, _issuance_proof: object) -> None:
        if _issuance_proof is not _ISSUANCE_TOKEN:
            raise TypeError("authenticated external attestation bytes are issued-only")
        if type(self.raw_bytes) is not bytes:
            raise TypeError("raw_bytes must be exact bytes")
        expected_values = (
            (self.authenticated_external_attestation_bytes_contract_version, _CONTRACT_VERSION),
            (self.profile_identity, PROFILE_IDENTITY),
            (self.source_contract_id, SOURCE_CONTRACT_ID),
            (self.source_schema_version, SOURCE_SCHEMA_VERSION),
            (self.trust_root_identity, TRUST_ROOT_IDENTITY),
        )
        if any(actual != expected for actual, expected in expected_values):
            raise ValueError("authenticated authority binding mismatch")
        if not _RAW_SHA256.fullmatch(self.raw_bytes_sha256):
            raise ValueError("invalid raw-bytes SHA-256")
        if not _SHA256.fullmatch(self.signature_identity):
            raise ValueError("invalid signature identity")
        if not _SHA256.fullmatch(self.authenticated_external_attestation_bytes_identity):
            raise ValueError("invalid authenticated evidence identity")
        if _sha256(self.raw_bytes) != self.raw_bytes_sha256:
            raise ValueError("raw bytes SHA-256 mismatch")
        expected_identity = _authenticated_identity(
            self.raw_bytes_sha256, self.signature_identity
        )
        if self.authenticated_external_attestation_bytes_identity != expected_identity:
            raise ValueError("authenticated evidence identity mismatch")


def _closed_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _parse_envelope(raw_bytes: bytes) -> dict[str, object]:
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        raise ValueError("UTF-8 BOM is prohibited")
    try:
        text = raw_bytes.decode("utf-8", errors="strict")
        value = json.loads(
            text,
            object_pairs_hook=_closed_object,
            parse_constant=lambda value: (_ for _ in ()).throw(
                ValueError(f"invalid JSON constant: {value}")
            ),
        )
    except UnicodeDecodeError as error:
        raise ValueError("invalid UTF-8") from error
    except json.JSONDecodeError as error:
        raise ValueError("invalid JSON envelope") from error
    if type(value) is not dict or frozenset(value) != _ENVELOPE_FIELDS:
        raise ValueError("envelope must contain the exact closed field inventory")
    if type(value["envelope_version"]) is not int or value["envelope_version"] != ENVELOPE_VERSION:
        raise ValueError("unsupported envelope version")
    return value


def _validate_attestation_id(value: object) -> None:
    if type(value) is not str or not 1 <= len(value) <= 128:
        raise ValueError("invalid attestation_id")
    codepoints = tuple(map(ord, value))
    if codepoints[0] in _EDGE_WHITESPACE or codepoints[-1] in _EDGE_WHITESPACE:
        raise ValueError("attestation_id has prohibited edge whitespace")
    if any(
        point <= 0x001F or 0x007F <= point <= 0x009F or 0xD800 <= point <= 0xDFFF
        for point in codepoints
    ):
        raise ValueError("attestation_id contains a prohibited code point")


def _validate_issued_at_utc(value: object) -> None:
    if type(value) is not str or (match := _UTC_SECONDS.fullmatch(value)) is None:
        raise ValueError("issued_at_utc must use exact RFC3339 UTC seconds form")
    year, month, day, hour, minute, second = map(int, match.groups())
    if year == 0 or hour > 23 or minute > 59 or second > 59:
        raise ValueError("issued_at_utc is outside the permitted range")
    try:
        dt.date(year, month, day)
    except ValueError as error:
        raise ValueError("issued_at_utc contains an invalid Gregorian date") from error


def _validate_record(value: object) -> dict[str, str]:
    if type(value) is not dict or frozenset(value) != _RECORD_FIELDS:
        raise ValueError("record must contain the exact closed field inventory")
    if any(type(item) is not str for item in value.values()):
        raise TypeError("all S15 semantic record fields must be exact strings")
    record = value
    _validate_attestation_id(record["attestation_id"])
    _validate_issued_at_utc(record["issued_at_utc"])
    if record["authority_id"] != AUTHORITY_ID:
        raise ValueError("authority_id mismatch")
    if not _SHA256.fullmatch(record["child_package_identity"]):
        raise ValueError("invalid child package identity")
    if not _RAW_SHA256.fullmatch(record["child_manifest_sha256"]):
        raise ValueError("invalid child manifest SHA-256")
    if not _SHA256.fullmatch(record["record_identity"]):
        raise ValueError("invalid record identity")
    projection = {key: record[key] for key in record if key != "record_identity"}
    if _sha256_identity(rfc8785.dumps(projection)) != record["record_identity"]:
        raise ValueError("record identity mismatch")
    return record


def _decode_signature(value: object) -> bytes:
    if type(value) is not str or not value.isascii():
        raise TypeError("signature must be an exact ASCII string")
    try:
        signature = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as error:
        raise ValueError("signature is not canonical RFC 4648 Base64") from error
    if len(signature) != 64 or base64.b64encode(signature).decode("ascii") != value:
        raise ValueError("signature is not canonical padded 64-byte Base64")
    return signature


def authenticate_external_attestation_bytes(
    raw_bytes: bytes,
) -> AuthenticatedExternalAttestationBytes:
    if type(raw_bytes) is not bytes:
        raise TypeError("raw_bytes must be exact bytes")
    envelope = _parse_envelope(raw_bytes)
    record = _validate_record(envelope["record"])
    signature = _decode_signature(envelope["signature"])
    try:
        Ed25519PublicKey.from_public_bytes(RAW_ED25519_PUBLIC_KEY).verify(
            signature, rfc8785.dumps(record)
        )
    except InvalidSignature as error:
        raise ValueError("S15 signature verification failed") from error
    raw_bytes_sha256 = _sha256(raw_bytes)
    signature_identity = _sha256_identity(signature)
    return AuthenticatedExternalAttestationBytes(
        authenticated_external_attestation_bytes_contract_version=_CONTRACT_VERSION,
        profile_identity=PROFILE_IDENTITY,
        source_contract_id=SOURCE_CONTRACT_ID,
        source_schema_version=SOURCE_SCHEMA_VERSION,
        raw_bytes=raw_bytes,
        raw_bytes_sha256=raw_bytes_sha256,
        trust_root_identity=TRUST_ROOT_IDENTITY,
        signature_identity=signature_identity,
        authenticated_external_attestation_bytes_identity=_authenticated_identity(
            raw_bytes_sha256, signature_identity
        ),
        _issuance_proof=_ISSUANCE_TOKEN,
    )
