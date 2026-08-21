"""Contract tests for source-backed reconciliation runtime input supply."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
import json

import pytest

from tests.research.temporal_stability._test_physical_factory import (
    make_validated_physical_dataset,
)
from tests.research.temporal_stability.physical_schema_fixture_factory import (
    build_minimal_valid_bytes,
)
from tests.research.temporal_stability.test_physical_schema_validation import (
    _authority as make_physical_authority,
)
from tests.research.temporal_stability.test_attested_reconciliation_execution_plan import (
    _build as build_attested_execution_plan,
)

from src.research.temporal_stability.physical_dataset_identity import (
    get_physical_dataset_identity,
)
from src.research.temporal_stability.physical_schema_validation import (
    validate_physical_schema,
)

from src.research.temporal_stability.authenticated_external_attestation_bytes import (
    authenticate_external_attestation_bytes,
)
from src.research.temporal_stability.validated_external_attestation import (
    validate_external_attestation,
)
from src.research.temporal_stability.runtime_observations import (
    ValidatedRuntimeObservationPair,
    validate_independent_runtime_observation_pair,
)
from tests.research.temporal_stability.test_runtime_observations import (
    _valid_runtime_pair_members,
)


PUBLIC_API = (
    "VerifiedRuntimeInputSupply",
    "supply_validated_physical_dataset",
    "supply_validated_external_attestation",
    "supply_validated_runtime_observation_pair",
)


def _module():
    from src.research.temporal_stability import (
        reconciliation_runtime_input_supply as module,
    )

    return module


def _plan():
    return build_attested_execution_plan()


def _valid_supply():
    plan = _plan()
    dataset = make_validated_physical_dataset(source_id="S04")
    return _module().supply_validated_physical_dataset(
        plan=plan,
        reconciliation_id="RECON_005",
        consumer_node_id="n01_load_csv_typed",
        input_ordinal=1,
        dataset=dataset,
    )


def test_public_source_supply_boundary_exists_and_is_immutable() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API
    supply = _valid_supply()
    with pytest.raises(FrozenInstanceError):
        supply.input_ordinal = 2


def test_valid_physical_source_supply_is_bound_to_exact_a9_input() -> None:
    supply = _valid_supply()

    assert supply.plan_identity == _plan().plan_identity
    assert supply.reconciliation_id == "RECON_005"
    assert supply.consumer_node_id == "n01_load_csv_typed"
    assert supply.input_ordinal == 1
    assert supply.value.source_id == "S04"
    assert supply.value_identity == get_physical_dataset_identity(supply.value)
    assert supply.supply_identity.startswith("sha256:")


def test_source_supply_rejects_valid_dataset_for_different_source_binding() -> None:
    with pytest.raises(ValueError):
        _module().supply_validated_physical_dataset(
            plan=_plan(),
            reconciliation_id="RECON_005",
            consumer_node_id="n01_load_csv_typed",
            input_ordinal=1,
            dataset=make_validated_physical_dataset(source_id="S02"),
        )


def test_source_supply_rejects_wrong_input_ordinal() -> None:
    with pytest.raises(ValueError):
        _module().supply_validated_physical_dataset(
            plan=_plan(),
            reconciliation_id="RECON_005",
            consumer_node_id="n01_load_csv_typed",
            input_ordinal=2,
            dataset=make_validated_physical_dataset(source_id="S04"),
        )


def test_equivalent_source_supplies_have_deterministic_identity() -> None:
    assert _valid_supply().supply_identity == _valid_supply().supply_identity


def test_issued_supply_rejects_carrier_identity_mutation() -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_valid_supply(), value_identity="sha256:" + "0" * 64)


S15_SIGNATURE = (
    "5alyoDPon4RS7NrCTloHKUr3SU1PhYzCv68ie635DuvOPBPgDx5yUpi4URixG+JZrQcoE+idSIU4DNl28zs6Ag=="
)

S15_RECORD_IDENTITY = (
    "sha256:a04f3d2d99ed23950c5ac92e355ccf1f92389dac337ab0815783ea3ffb0f46f7"
)


def _validated_external_attestation():
    record = {
        "attestation_id": "S15-TEST-VECTOR-001",
        "authority_id": "MDE_EXTERNAL_RELEASE_AUTHORITY_V1",
        "child_manifest_sha256": "2" * 64,
        "child_package_identity": "sha256:" + "1" * 64,
        "issued_at_utc": "2026-08-21T00:00:00Z",
        "record_identity": S15_RECORD_IDENTITY,
    }
    raw_bytes = json.dumps(
        {
            "envelope_version": 1,
            "record": record,
            "signature": S15_SIGNATURE,
        },
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return validate_external_attestation(
        authenticate_external_attestation_bytes(raw_bytes)
    )


def _valid_external_attestation_supply():
    return _module().supply_validated_external_attestation(
        plan=_plan(),
        reconciliation_id="RECON_023",
        consumer_node_id="n02_load_external_attestation",
        input_ordinal=1,
        attestation=_validated_external_attestation(),
    )


def test_valid_external_attestation_supply_is_bound_to_exact_a9_input() -> None:
    attestation = _validated_external_attestation()
    supply = _valid_external_attestation_supply()

    assert supply.plan_identity == _plan().plan_identity
    assert supply.reconciliation_id == "RECON_023"
    assert supply.consumer_node_id == "n02_load_external_attestation"
    assert supply.input_ordinal == 1
    assert supply.value is not None
    assert supply.value.source_contract_id == "S15"
    assert supply.value_identity == attestation.external_attestation_identity
    assert supply.supply_identity.startswith("sha256:")


def test_external_attestation_supply_rejects_wrong_consumer_coordinate() -> None:
    with pytest.raises(ValueError):
        _module().supply_validated_external_attestation(
            plan=_plan(),
            reconciliation_id="RECON_023",
            consumer_node_id="n02_load_external_attestation",
            input_ordinal=2,
            attestation=_validated_external_attestation(),
        )


def test_external_attestation_supply_cannot_replay_onto_physical_binding() -> None:
    with pytest.raises(ValueError):
        _module().supply_validated_external_attestation(
            plan=_plan(),
            reconciliation_id="RECON_005",
            consumer_node_id="n01_load_csv_typed",
            input_ordinal=1,
            attestation=_validated_external_attestation(),
        )


def test_external_attestation_supply_identity_is_deterministic() -> None:
    assert (
        _valid_external_attestation_supply().supply_identity
        == _valid_external_attestation_supply().supply_identity
    )


def test_issued_external_attestation_supply_rejects_identity_mutation() -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(
            _valid_external_attestation_supply(),
            value_identity="sha256:" + "0" * 64,
        )


def _validated_json_dataset(source_id: str = "S13"):
    raw_bytes = build_minimal_valid_bytes(source_id)

    dataset = validate_physical_schema(
        make_physical_authority(
            source_id,
            raw_bytes,
        )
    )

    assert dataset.format == "JSON"

    return dataset


def _valid_json_supply():
    return _module().supply_validated_physical_dataset(
        plan=_plan(),
        reconciliation_id="RECON_015",
        consumer_node_id="n01_load_json_typed",
        input_ordinal=1,
        dataset=_validated_json_dataset("S13"),
    )


def test_valid_json_source_supply_is_bound_to_exact_a9_input() -> None:
    supply = _valid_json_supply()

    assert supply.plan_identity == _plan().plan_identity
    assert supply.reconciliation_id == "RECON_015"
    assert supply.consumer_node_id == "n01_load_json_typed"
    assert supply.input_ordinal == 1
    assert supply.value.source_id == "S13"
    assert supply.value.format == "JSON"
    assert supply.value_identity == get_physical_dataset_identity(
        supply.value
    )


def test_json_source_supply_rejects_dataset_for_different_source_binding() -> None:
    with pytest.raises(ValueError):
        _module().supply_validated_physical_dataset(
            plan=_plan(),
            reconciliation_id="RECON_015",
            consumer_node_id="n01_load_json_typed",
            input_ordinal=1,
            dataset=_validated_json_dataset("S18"),
        )


def test_json_source_supply_rejects_physical_csv_binding() -> None:
    with pytest.raises(ValueError):
        _module().supply_validated_physical_dataset(
            plan=_plan(),
            reconciliation_id="RECON_005",
            consumer_node_id="n01_load_csv_typed",
            input_ordinal=1,
            dataset=_validated_json_dataset("S13"),
        )


def test_equivalent_json_source_supplies_have_deterministic_identity() -> None:
    assert (
        _valid_json_supply().supply_identity
        == _valid_json_supply().supply_identity
    )


def _validated_runtime_pair() -> ValidatedRuntimeObservationPair:
    baseline, rerun = _valid_runtime_pair_members()

    return validate_independent_runtime_observation_pair(
        baseline,
        rerun,
    )


def _valid_runtime_pair_supply(
    *,
    source_id: str = "S08",
):
    if source_id == "S08":
        node_id = "n01_load_comparative_snapshot"
    elif source_id == "S09":
        node_id = "n02_load_comparative_snapshot"
    else:
        raise AssertionError("unsupported runtime pair test source")

    return _module().supply_validated_runtime_observation_pair(
        plan=_plan(),
        reconciliation_id="RECON_010",
        consumer_node_id=node_id,
        input_ordinal=1,
        pair=_validated_runtime_pair(),
    )


def test_valid_runtime_pair_supply_is_bound_to_baseline_a9_input() -> None:
    supply = _valid_runtime_pair_supply(source_id="S08")

    assert supply.plan_identity == _plan().plan_identity
    assert supply.reconciliation_id == "RECON_010"
    assert supply.consumer_node_id == "n01_load_comparative_snapshot"
    assert supply.input_ordinal == 1
    assert type(supply.value) is ValidatedRuntimeObservationPair
    assert supply.value.baseline.source_id == "S08"
    assert supply.value.independent_rerun.source_id == "S09"
    assert supply.value_identity.startswith("sha256:")
    assert supply.supply_identity.startswith("sha256:")


def test_valid_runtime_pair_supply_is_bound_to_rerun_a9_input() -> None:
    supply = _valid_runtime_pair_supply(source_id="S09")

    assert supply.reconciliation_id == "RECON_010"
    assert supply.consumer_node_id == "n02_load_comparative_snapshot"
    assert supply.input_ordinal == 1
    assert type(supply.value) is ValidatedRuntimeObservationPair


def test_runtime_pair_supply_identity_distinguishes_exact_a9_binding() -> None:
    baseline = _valid_runtime_pair_supply(source_id="S08")
    rerun = _valid_runtime_pair_supply(source_id="S09")

    assert baseline.value_identity == rerun.value_identity
    assert baseline.supply_identity != rerun.supply_identity


def test_runtime_pair_supply_rejects_replay_onto_physical_binding() -> None:
    with pytest.raises(ValueError):
        _module().supply_validated_runtime_observation_pair(
            plan=_plan(),
            reconciliation_id="RECON_005",
            consumer_node_id="n01_load_csv_typed",
            input_ordinal=1,
            pair=_validated_runtime_pair(),
        )


def test_runtime_pair_supply_rejects_wrong_input_type() -> None:
    with pytest.raises(TypeError):
        _module().supply_validated_runtime_observation_pair(
            plan=_plan(),
            reconciliation_id="RECON_010",
            consumer_node_id="n01_load_comparative_snapshot",
            input_ordinal=1,
            pair=object(),
        )


def test_runtime_pair_value_identity_is_deterministic() -> None:
    first = _valid_runtime_pair_supply(source_id="S08")
    second = _valid_runtime_pair_supply(source_id="S08")

    assert first.value_identity == second.value_identity
    assert first.supply_identity == second.supply_identity


def test_issued_runtime_pair_supply_rejects_value_identity_mutation() -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(
            _valid_runtime_pair_supply(source_id="S08"),
            value_identity="sha256:" + "0" * 64,
        )
