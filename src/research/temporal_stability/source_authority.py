from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from src.research.temporal_stability.artifact_attestation import (
    ArtifactAttestedSource,
)
from src.research.temporal_stability.source_contract_domain import (
    A1FailureCode,
)
from src.research.temporal_stability.source_contract_registry import (
    get_contract_version,
    get_source_contract,
)


_RAW_SHA256_LENGTH = 64
_LOWERCASE_HEXADECIMAL = frozenset("0123456789abcdef")
_SOURCE_AUTHORITY_TOKEN = object()


def _require_nonempty(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must be a non-empty string")


def _require_raw_sha256(value: str, field_name: str) -> None:
    if (
        not isinstance(value, str)
        or len(value) != _RAW_SHA256_LENGTH
        or any(character not in _LOWERCASE_HEXADECIMAL for character in value)
    ):
        raise ValueError(
            f"{field_name} must be exactly 64 lowercase hexadecimal characters"
        )


@dataclass(frozen=True)
class SourceAuthorityRequest:
    source_id: str
    artifact_path: Path
    attestation: ArtifactAttestedSource

    def __post_init__(self) -> None:
        _require_nonempty(self.source_id, "source_id")
        if not isinstance(self.artifact_path, Path):
            raise TypeError("artifact_path must be a Path")
        if not isinstance(self.attestation, ArtifactAttestedSource):
            raise TypeError(
                "attestation must be an ArtifactAttestedSource"
            )


@dataclass(frozen=True)
class ValidatedAuthorityResult:
    source_id: str
    artifact_path: Path
    raw_bytes: bytes
    sha256: str
    byte_count: int
    authority_type: str
    contract_version: int
    _token: object
    validation_state: str = "VALIDATED"

    def __post_init__(self) -> None:
        if self._token is not _SOURCE_AUTHORITY_TOKEN:
            raise ValueError(
                "ValidatedAuthorityResult must originate from source authority validation"
            )
        _require_nonempty(self.source_id, "source_id")
        if not isinstance(self.artifact_path, Path) or not self.artifact_path.is_absolute():
            raise ValueError("artifact_path must be an absolute Path")
        if not isinstance(self.raw_bytes, bytes):
            raise TypeError("raw_bytes must be bytes")
        _require_raw_sha256(self.sha256, "sha256")
        if self.byte_count != len(self.raw_bytes):
            raise ValueError("byte_count must equal the raw byte length")
        _require_nonempty(self.authority_type, "authority_type")
        if (
            not isinstance(self.contract_version, int)
            or self.contract_version < 1
        ):
            raise ValueError("contract_version must be a positive integer")
        if self.validation_state != "VALIDATED":
            raise ValueError("validation_state must be VALIDATED")


class SourceAuthorityValidationError(ValueError):
    def __init__(
        self,
        message: str,
        *,
        failure_code: A1FailureCode = A1FailureCode.AUTHORITY_FAILURE,
    ) -> None:
        super().__init__(message)
        self.failure_code = failure_code


def _validate_registry_binding(
    request: SourceAuthorityRequest,
) -> None:
    try:
        contract = get_source_contract(request.source_id)
    except KeyError as error:
        raise SourceAuthorityValidationError(
            f"unknown source identity: {request.source_id}"
        ) from error

    attestation = request.attestation

    if attestation.source_id != request.source_id:
        raise SourceAuthorityValidationError(
            "artifact attestation source binding mismatch"
        )

    if attestation.authority_type != (
        contract.authority.authority_type
    ):
        raise SourceAuthorityValidationError(
            "authority type mismatch"
        )

    if attestation.contract_version != get_contract_version():
        raise SourceAuthorityValidationError(
            "contract version mismatch"
        )

    if attestation.source_schema_version != (
        contract.authority.source_schema_version
    ):
        raise SourceAuthorityValidationError(
            "source schema version mismatch"
        )


def _resolve_regular_file(path: Path) -> Path:
    if path.is_symlink():
        raise SourceAuthorityValidationError(
            "source artifact must not be a symbolic link"
        )
    if not path.exists():
        raise FileNotFoundError(f"source artifact does not exist: {path}")

    resolved = path.resolve(strict=True)
    if not resolved.is_file():
        raise SourceAuthorityValidationError(
            "source artifact must be a regular file"
        )
    return resolved


def validate_source_authority(
    request: SourceAuthorityRequest,
) -> ValidatedAuthorityResult:
    if not isinstance(request, SourceAuthorityRequest):
        raise TypeError("request must be a SourceAuthorityRequest")

    _validate_registry_binding(request)
    artifact_path = _resolve_regular_file(request.artifact_path)
    raw_bytes = artifact_path.read_bytes()
    observed_sha256 = hashlib.sha256(raw_bytes).hexdigest()

    if observed_sha256 != request.attestation.expected_sha256:
        raise SourceAuthorityValidationError(
            f"source artifact digest mismatch: {request.source_id}"
        )

    return ValidatedAuthorityResult(
        source_id=request.source_id,
        artifact_path=artifact_path,
        raw_bytes=raw_bytes,
        sha256=observed_sha256,
        byte_count=len(raw_bytes),
        authority_type=request.attestation.authority_type,
        contract_version=request.attestation.contract_version,
        _token=_SOURCE_AUTHORITY_TOKEN,
    )
