"""Semantic contract for authority-bound reconciliation observations."""

from __future__ import annotations

import hashlib
from dataclasses import fields, replace
from pathlib import Path
from types import SimpleNamespace

import pytest

import src.research.temporal_stability.runtime_observations as runtime
from src.research.temporal_stability.runtime_observation_authority import (
    build_runtime_authority_request,
    build_runtime_observation_authority,
)
from src.research.temporal_stability.source_contract_domain import (
    A1FailureCode,
    RuntimeObservationRole,
)
from src.research.temporal_stability.source_contract_registry import (
    get_source_contract,
)


def _identity(label: str) -> str:
    return f"sha256:{hashlib.sha256(label.encode('utf-8')).hexdigest()}"


def _authority(
    source_id: str = "S08",
    *,
    inventory: tuple[str, ...] | None = None,
    operational_root_fingerprint: str = "opaque-root",
):
    contract = get_source_contract(source_id).runtime_observation_contract
    assert contract is not None
    resolved_inventory = (
        inventory
        if inventory is not None
        else contract.declared_inventory or ("a.txt",)
    )
    request = build_runtime_authority_request(
        source_id=source_id,
        execution_identity=_identity(f"{source_id}-execution"),
        scientific_run_identity=_identity("scientific-run"),
        implementation_identity=_identity("implementation"),
        package_instance_identity=_identity(f"{source_id}-package"),
        generation_provenance_identity=_identity("generation"),
        frozen_input_identities=(_identity("input"),),
        operational_root_fingerprint=operational_root_fingerprint,
        requested_inventory=resolved_inventory,
    )
    return build_runtime_observation_authority(request)


def _write_tree(root: Path, inventory: tuple[str, ...] = ("a.txt",)) -> None:
    for relative_path in inventory:
        destination = root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(relative_path.encode("utf-8"))


@pytest.mark.parametrize(
    ("source_id", "expected_role"),
    (
        ("S08", RuntimeObservationRole.BASELINE),
        ("S09", RuntimeObservationRole.INDEPENDENT_RERUN),
        ("S21", RuntimeObservationRole.FUTURE_TEMPORAL_PACKAGE),
    ),
)
def test_canonical_authority_builds_canonical_observation(
    tmp_path: Path,
    source_id: str,
    expected_role: RuntimeObservationRole,
) -> None:
    authority = _authority(source_id)
    _write_tree(tmp_path, authority.expected_inventory)

    observation = runtime.build_runtime_package_observation(
        source_id,
        authority,
        tmp_path,
    )
    contract = get_source_contract(source_id).runtime_observation_contract
    assert contract is not None

    assert type(observation) is runtime.RuntimePackageObservation
    assert observation.authority is authority
    assert observation.source_id == source_id
    assert observation.role is expected_role
    assert observation.runtime_contract_version == contract.runtime_contract_version
    assert tuple(entry.relative_path for entry in observation.entries) == (
        authority.expected_inventory
    )


def test_authority_field_inventory_includes_source_id() -> None:
    names = tuple(field.name for field in fields(runtime.RuntimeObservationAuthority))

    assert names[0:2] == ("authority_contract_version", "source_id")


@pytest.mark.parametrize("source_id", ("S08", "S09", "S21"))
def test_issued_authority_preserves_verified_request_source(source_id: str) -> None:
    authority = _authority(source_id)

    assert authority.source_id == source_id


def test_authority_identity_projection_is_sensitive_to_source_id() -> None:
    authority = _authority("S08")
    changed = SimpleNamespace(**vars(authority))
    changed.source_id = "S09"

    assert runtime._runtime_authority_identity(changed) != authority.authority_identity


@pytest.mark.parametrize("invalid", ("", b"S08"))
def test_authority_rejects_invalid_source_id(invalid: object) -> None:
    with pytest.raises(ValueError, match="source_id"):
        replace(_authority(), source_id=invalid)


def test_authority_validation_precedes_filesystem_acquisition(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    authority = _authority("S08")
    entered_filesystem = False

    def fail_if_called(path: Path):
        nonlocal entered_filesystem
        entered_filesystem = True
        raise AssertionError("filesystem acquisition must not run")

    monkeypatch.setattr(runtime, "_snapshot_root_metadata", fail_if_called)

    with pytest.raises(runtime.RuntimeObservationValidationError):
        runtime.build_runtime_package_observation(
            "S09",
            authority,
            tmp_path,
        )

    assert entered_filesystem is False


@pytest.mark.parametrize(
    ("authority_source", "requested_source"),
    (
        ("S08", "S09"),
        ("S09", "S08"),
        ("S08", "S21"),
        ("S21", "S08"),
    ),
)
def test_cross_source_authority_is_rejected_as_binding_failure(
    authority_source: str,
    requested_source: str,
) -> None:
    authority = _authority(authority_source)

    with pytest.raises(runtime.RuntimeObservationValidationError) as error:
        runtime.validate_runtime_observation_authority(
            requested_source,
            authority,
        )

    assert error.value.failure_code is A1FailureCode.BINDING_FAILURE
    assert str(error.value) == "runtime authority source binding mismatch"


def test_observation_preserves_changed_upstream_authority_object(
    tmp_path: Path,
) -> None:
    _write_tree(tmp_path)
    first = _authority(operational_root_fingerprint="opaque-one")
    second = _authority(operational_root_fingerprint="opaque-two")

    first_observation = runtime.build_runtime_package_observation(
        "S08", first, tmp_path
    )
    second_observation = runtime.build_runtime_package_observation(
        "S08", second, tmp_path
    )

    assert first_observation.authority is first
    assert second_observation.authority is second
    assert first_observation.authority is not second_observation.authority
    assert first_observation.authority.operational_root_fingerprint == "opaque-one"
    assert second_observation.authority.operational_root_fingerprint == "opaque-two"


def test_builder_returns_final_validator_result(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    authority = _authority()
    _write_tree(tmp_path)
    captured = []
    sentinel = object()

    def validate(observation):
        captured.append(observation)
        return sentinel

    monkeypatch.setattr(runtime, "validate_runtime_package_observation", validate)

    result = runtime.build_runtime_package_observation(
        "S08",
        authority,
        tmp_path,
    )

    assert len(captured) == 1
    assert type(captured[0]) is runtime.RuntimePackageObservation
    assert captured[0].authority is authority
    assert result is sentinel
