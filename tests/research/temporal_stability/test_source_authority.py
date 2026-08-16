from __future__ import annotations

import hashlib
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from src.research.temporal_stability.artifact_attestation import (
    attest_source_artifact,
)
from src.research.temporal_stability.source_authority import (
    SourceAuthorityRequest,
    SourceAuthorityValidationError,
    ValidatedAuthorityResult,
    validate_source_authority,
)
from src.research.temporal_stability.source_contract_domain import (
    A1FailureCode,
)
from src.research.temporal_stability.source_contract_registry import (
    get_contract_version,
    get_source_contract,
)


def _request(path: Path, content: bytes) -> SourceAuthorityRequest:
    contract = get_source_contract("S02")
    digest = hashlib.sha256(content).hexdigest()

    return SourceAuthorityRequest(
        source_id=contract.contract_id,
        artifact_path=path,
        attestation=attest_source_artifact(
            source_id=contract.contract_id,
            artifact_identity="sha256:" + digest,
            expected_sha256=digest,
            authority_type=contract.authority.authority_type,
            contract_version=get_contract_version(),
            source_schema_version=(
                contract.authority.source_schema_version
            ),
            issuer_identity="sha256:" + ("0" * 64),
        ),
    )


def test_validates_regular_file_authority_from_exact_raw_bytes(
    tmp_path: Path,
) -> None:
    content = b"\xff\x00not-csv-or-json\r\n"
    artifact = tmp_path / "lineage.bin"
    artifact.write_bytes(content)
    request = _request(artifact, content)

    result = validate_source_authority(request)

    assert result.source_id == "S02"
    assert result.artifact_path == artifact.resolve(strict=True)
    assert result.raw_bytes == content
    assert result.sha256 == hashlib.sha256(content).hexdigest()
    assert result.byte_count == len(content)
    assert result.authority_type == request.attestation.authority_type
    assert result.contract_version == request.attestation.contract_version
    assert result.validation_state == "VALIDATED"


def test_validation_does_not_parse_artifact_content(tmp_path: Path) -> None:
    content = b"\xff\xfe\x00invalid-utf8-is-still-raw-authority"
    artifact = tmp_path / "opaque.bin"
    artifact.write_bytes(content)

    result = validate_source_authority(_request(artifact, content))

    assert result.raw_bytes == content


def test_missing_artifact_fails_closed(tmp_path: Path) -> None:
    missing = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError, match="source artifact"):
        validate_source_authority(_request(missing, b"missing"))


def test_directory_is_not_a_regular_file(tmp_path: Path) -> None:
    with pytest.raises(
        SourceAuthorityValidationError,
        match="regular file",
    ) as error:
        validate_source_authority(_request(tmp_path, b""))

    assert error.value.failure_code is A1FailureCode.AUTHORITY_FAILURE


def test_symbolic_link_is_rejected(tmp_path: Path) -> None:
    content = b"frozen"
    target = tmp_path / "target.csv"
    target.write_bytes(content)
    link = tmp_path / "linked.csv"
    link.symlink_to(target)

    with pytest.raises(
        SourceAuthorityValidationError,
        match="symbolic link",
    ) as error:
        validate_source_authority(_request(link, content))

    assert error.value.failure_code is A1FailureCode.AUTHORITY_FAILURE


def test_digest_mismatch_fails_closed(tmp_path: Path) -> None:
    artifact = tmp_path / "artifact.csv"
    artifact.write_bytes(b"observed")
    request = _request(artifact, b"expected")

    with pytest.raises(
        SourceAuthorityValidationError,
        match="digest mismatch",
    ) as error:
        validate_source_authority(request)

    assert error.value.failure_code is A1FailureCode.AUTHORITY_FAILURE


@pytest.mark.parametrize(
    "digest",
    (
        "",
        "sha256:" + "a" * 64,
        "A" * 64,
        "g" * 64,
        "a" * 63,
        "a" * 65,
    ),
)
def test_request_rejects_noncanonical_raw_sha256(
    tmp_path: Path,
    digest: str,
) -> None:
    contract = get_source_contract("S02")

    with pytest.raises(ValueError, match="expected_sha256"):
        attest_source_artifact(
            source_id="S02",
            artifact_identity="sha256:" + ("a" * 64),
            expected_sha256=digest,
            authority_type=contract.authority.authority_type,
            contract_version=get_contract_version(),
            source_schema_version=contract.authority.source_schema_version,
            issuer_identity="sha256:" + ("0" * 64),
        )


def test_unknown_source_identity_fails_before_filesystem_access(
    tmp_path: Path,
) -> None:
    request = SourceAuthorityRequest(
        source_id="S99",
        artifact_path=tmp_path / "does-not-exist.csv",
        attestation=attest_source_artifact(
            source_id="S99",
            artifact_identity="sha256:" + ("a" * 64),
            expected_sha256="a" * 64,
            authority_type="frozen_a1_contract",
            contract_version=get_contract_version(),
            source_schema_version=1,
            issuer_identity="sha256:" + ("0" * 64),
        ),
    )

    with pytest.raises(
        SourceAuthorityValidationError,
        match="unknown source",
    ) as error:
        validate_source_authority(request)

    assert error.value.failure_code is A1FailureCode.AUTHORITY_FAILURE


def test_authority_type_must_match_registry_binding(tmp_path: Path) -> None:
    content = b"content"
    artifact = tmp_path / "artifact.csv"
    artifact.write_bytes(content)
    request = SourceAuthorityRequest(
        source_id="S02",
        artifact_path=artifact,
        attestation=attest_source_artifact(
            source_id="S02",
            artifact_identity="sha256:" + hashlib.sha256(content).hexdigest(),
            expected_sha256=hashlib.sha256(content).hexdigest(),
            authority_type="other_authority",
            contract_version=get_contract_version(),
            source_schema_version=1,
            issuer_identity="sha256:" + ("0" * 64),
        ),
    )

    with pytest.raises(
        SourceAuthorityValidationError,
        match="authority type",
    ) as error:
        validate_source_authority(request)

    assert error.value.failure_code is A1FailureCode.AUTHORITY_FAILURE


def test_contract_version_must_match_frozen_registry(tmp_path: Path) -> None:
    content = b"content"
    artifact = tmp_path / "artifact.csv"
    artifact.write_bytes(content)
    contract = get_source_contract("S02")
    request = SourceAuthorityRequest(
        source_id="S02",
        artifact_path=artifact,
        attestation=attest_source_artifact(
            source_id="S02",
            artifact_identity="sha256:" + hashlib.sha256(content).hexdigest(),
            expected_sha256=hashlib.sha256(content).hexdigest(),
            authority_type=contract.authority.authority_type,
            contract_version=get_contract_version() + 1,
            source_schema_version=1,
            issuer_identity="sha256:" + ("0" * 64),
        ),
    )

    with pytest.raises(
        SourceAuthorityValidationError,
        match="contract version",
    ) as error:
        validate_source_authority(request)

    assert error.value.failure_code is A1FailureCode.AUTHORITY_FAILURE


def test_request_and_result_are_immutable(tmp_path: Path) -> None:
    content = b"content"
    artifact = tmp_path / "artifact.csv"
    artifact.write_bytes(content)
    request = _request(artifact, content)
    result = validate_source_authority(request)

    with pytest.raises(FrozenInstanceError):
        request.source_id = "S03"  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        result.source_id = "S03"  # type: ignore[misc]
