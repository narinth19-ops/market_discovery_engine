from __future__ import annotations

from tests.research.temporal_stability._test_physical_factory import (
    make_validated_physical_dataset,
)

import hashlib
import json
from pathlib import Path
from dataclasses import replace

import pytest

from src.research.temporal_stability.artifact_attestation import (
    attest_source_artifact,
)

from src.research.temporal_stability.logical_views import (
    ValidatedCohortView,
    ValidatedLogicalView,
)
from src.research.temporal_stability.physical_schema_validation import (
    ValidatedPhysicalDataset,
)
from src.research.temporal_stability.runtime_observations import (
    PackageTreeEntry,
    RuntimeObservationAuthority,
    RuntimePackageObservation,
    validate_future_package_observation,
    validate_runtime_package_observation,
)
from src.research.temporal_stability.runtime_observation_authority import (
    build_runtime_authority_request,
    build_runtime_observation_authority,
)
from src.research.temporal_stability.source_authority import (
    SourceAuthorityRequest,
    ValidatedAuthorityResult,
    validate_source_authority,
)
from src.research.temporal_stability.source_contract_registry import (
    get_contract_version,
    get_source_contract,
)


def _identity(label: str) -> str:
    return "sha256:" + hashlib.sha256(label.encode("utf-8")).hexdigest()


def _raw_digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _forged_source_result(
    *,
    raw_bytes: bytes = b"source",
    sha256: str | None = None,
    byte_count: int | None = None,
    contract_version: int | None = None,
    source_id: str = "S02",
) -> ValidatedAuthorityResult:
    contract = get_source_contract(source_id)
    return ValidatedAuthorityResult(
        source_id=source_id,
        artifact_path=Path("/forged/a1/source.csv"),
        raw_bytes=raw_bytes,
        sha256=sha256 or _raw_digest(raw_bytes),
        byte_count=len(raw_bytes) if byte_count is None else byte_count,
        authority_type=contract.authority.authority_type,
        contract_version=(
            get_contract_version()
            if contract_version is None
            else contract_version
        ),
    )


# Source authority: five RED contracts.


def test_source_rejects_directly_forged_validated_authority_result() -> None:
    with pytest.raises((TypeError, ValueError)):
        _forged_source_result()


def test_source_rejects_caller_owned_digest_as_authority(tmp_path: Path) -> None:
    content = b"caller-selected-content"
    artifact = tmp_path / "source.csv"
    artifact.write_bytes(content)

    result = object.__new__(ValidatedAuthorityResult)
    object.__setattr__(result, "source_id", "S02")
    object.__setattr__(result, "artifact_path", artifact.resolve())
    object.__setattr__(result, "raw_bytes", content)
    object.__setattr__(result, "sha256", _raw_digest(content))
    object.__setattr__(result, "byte_count", len(content))
    object.__setattr__(
        result,
        "authority_type",
        get_source_contract("S02").authority.authority_type,
    )
    object.__setattr__(
        result,
        "contract_version",
        get_contract_version(),
    )
    object.__setattr__(result, "_token", object())

    with pytest.raises((TypeError, ValueError)):
        validate_runtime_package_observation(result)


def test_source_rejects_inconsistent_byte_evidence() -> None:
    with pytest.raises((TypeError, ValueError)):
        _forged_source_result(raw_bytes=b"changed", sha256=_raw_digest(b"old-old"))


def test_source_rejects_unattested_schema_authority() -> None:
    with pytest.raises((TypeError, ValueError)):
        _forged_source_result(contract_version=get_contract_version() + 1)


def test_source_rejects_bypassed_acquisition_evidence() -> None:
    with pytest.raises((TypeError, ValueError)):
        _forged_source_result()


def _physical(**changes: object) -> ValidatedPhysicalDataset:
    values: dict[str, object] = {
        "source_id": "S02",
        "raw_bytes": b"a\n",
        "sha256": _raw_digest(b"a\n"),
        "byte_count": 2,
        "authority_type": get_source_contract("S02").authority.authority_type,
        "contract_version": get_contract_version(),
        "source_schema_version": 1,
        "format": "CSV",
        "field_names": ("value",),
        "rows": (("a",),),
    }
    values.update(changes)
    return make_validated_physical_dataset(**values)  # type: ignore[arg-type]


# Physical handoff: five RED contracts.


def test_physical_rejects_changed_raw_bytes_with_old_digest() -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_physical(), raw_bytes=b"b\n")


def test_physical_rejects_invalid_byte_count() -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_physical(), byte_count=999)


def test_physical_rejects_forged_parsed_rows() -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_physical(), rows=(("fabricated",),))


def test_physical_rejects_schema_version_mismatch() -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_physical(), source_schema_version=999)


def test_physical_rejects_invalid_source_binding() -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_physical(), source_id="S03")


def _logical(carrier: type[ValidatedCohortView] | type[ValidatedLogicalView], **changes: object):
    values: dict[str, object] = {
        "view_id": "LV_FORGED",
        "view_contract_version": 1,
        "input_identities": (("S02", "physical", _identity("input")),),
        "field_names": ("candidate",),
        "records": (("alpha",),),
        "record_count": 1,
        "identity_count": 1,
        "view_identity": _identity("caller-owned-view"),
    }
    values.update(changes)
    return carrier(**values)  # type: ignore[arg-type]


# Logical consumption: four RED contracts.


def test_logical_rejects_forged_cohort_identity() -> None:
    with pytest.raises((TypeError, ValueError)):
        _logical(ValidatedCohortView)


def test_logical_rejects_altered_rows_with_old_identity() -> None:
    with pytest.raises((TypeError, ValueError)):
        _logical(ValidatedLogicalView, records=(("changed",),))


def test_logical_rejects_invalid_input_identity() -> None:
    with pytest.raises((TypeError, ValueError)):
        _logical(
            ValidatedLogicalView,
            input_identities=(("S02", "physical", "caller-owned"),),
        )


def test_logical_rejects_contract_mismatch() -> None:
    with pytest.raises((TypeError, ValueError)):
        _logical(ValidatedLogicalView, view_contract_version=999)


def _runtime_authority(source_id: str = "S08", **changes: object) -> RuntimeObservationAuthority:
    contract = get_source_contract(source_id).runtime_observation_contract
    assert contract is not None
    values: dict[str, object] = {
        "authority_contract_version": contract.authority_requirement.authority_contract_version,
        "execution_identity": _identity("execution"),
        "scientific_run_identity": _identity("run"),
        "implementation_identity": _identity("implementation"),
        "package_instance_identity": _identity("package"),
        "generation_provenance_identity": _identity("generation"),
        "frozen_input_identities": (_identity("input"),),
        "operational_root_fingerprint": "caller-owned-root",
        "package_contract_identity": _identity("package-contract"),
        "package_contract_version": 1,
        "expected_inventory": ("a.txt",),
        "entry_ordering": contract.ordering,
        "authenticated": True,
    }
    values.update(changes)
    return RuntimeObservationAuthority(**values)  # type: ignore[arg-type]


def _entry(path: str, content: bytes) -> PackageTreeEntry:
    return PackageTreeEntry(
        relative_path=path,
        byte_count=len(content),
        sha256=_raw_digest(content),
        content_bytes=content,
    )


# Runtime authority: five RED contracts.


def test_runtime_rejects_authenticated_true_without_issuer_proof() -> None:
    with pytest.raises((TypeError, ValueError)):
        _runtime_authority()


def test_runtime_rejects_forged_authority_identity() -> None:
    with pytest.raises((TypeError, ValueError)):
        _runtime_authority(execution_identity=_identity("forged"))


def test_runtime_rejects_missing_issuer_evidence() -> None:
    with pytest.raises((TypeError, ValueError)):
        _runtime_authority()


def test_runtime_rejects_invalid_package_binding() -> None:
    with pytest.raises((TypeError, ValueError)):
        _runtime_authority(package_contract_identity=_identity("unissued-package"))


def test_runtime_rejects_unauthorized_observation() -> None:
    with pytest.raises((TypeError, ValueError)):
        authority = _runtime_authority()
        observation = RuntimePackageObservation(
            source_id="S08",
            runtime_contract_version=1,
            role=get_source_contract("S08").runtime_observation_contract.role,  # type: ignore[union-attr]
            authority=authority,
            entries=(_entry("a.txt", b"a"),),
        )
        validate_runtime_package_observation(observation)


def _future_observation(manifest_bytes: bytes) -> RuntimePackageObservation:
    contract = get_source_contract("S21").runtime_observation_contract
    assert contract is not None
    request = build_runtime_authority_request(
        source_id="S21",
        execution_identity=_identity("execution"),
        scientific_run_identity=_identity("run"),
        implementation_identity=_identity("implementation"),
        package_instance_identity=_identity("package"),
        generation_provenance_identity=_identity("generation"),
        frozen_input_identities=(_identity("input"),),
        operational_root_fingerprint="issued-root",
        requested_inventory=contract.declared_inventory,
    )
    authority = build_runtime_observation_authority(request)
    entries = tuple(
        _entry(
            path,
            manifest_bytes if path == contract.manifest_path else path.encode("utf-8"),
        )
        for path in contract.declared_inventory
    )
    return RuntimePackageObservation(
        source_id="S21",
        runtime_contract_version=contract.runtime_contract_version,
        role=contract.role,
        authority=authority,
        entries=entries,
    )


_INVALID_MANIFESTS = (
    pytest.param(b"not-json", id="invalid-json"),
    pytest.param(b'{"schema_version":999}', id="schema-mismatch"),
    pytest.param(b"{}", id="missing-keys"),
    pytest.param(
        json.dumps({"artifact_sha256": "0" * 64}, separators=(",", ":")).encode(),
        id="invalid-artifact-hash",
    ),
    pytest.param(
        json.dumps({"artifact_bytes": "different"}, separators=(",", ":")).encode(),
        id="byte-mismatch",
    ),
    pytest.param(
        json.dumps({"artifacts": ["b", "a"]}, separators=(",", ":")).encode(),
        id="ordering-mismatch",
    ),
    pytest.param(
        json.dumps({"scientific_run_identity": _identity("wrong-run")}, separators=(",", ":")).encode(),
        id="run-identity-mismatch",
    ),
    pytest.param(
        json.dumps({"package_identity": _identity("wrong-package")}, separators=(",", ":")).encode(),
        id="package-identity-mismatch",
    ),
)


# S21 manifest execution: eight RED contracts.


@pytest.mark.parametrize("manifest_bytes", _INVALID_MANIFESTS)
def test_s21_handoff_accepts_runtime_authority_before_manifest_semantic_validation(
    manifest_bytes: bytes,
) -> None:
    observation = _future_observation(manifest_bytes)

    validated = validate_future_package_observation(observation)

    assert validated.observation is observation
