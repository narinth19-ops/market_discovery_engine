"""Contract tests for source-backed reconciliation runtime input supply."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, replace

import pytest

from tests.research.temporal_stability._test_physical_factory import (
    make_validated_physical_dataset,
)
from tests.research.temporal_stability.test_attested_reconciliation_execution_plan import (
    _build as build_attested_execution_plan,
)

from src.research.temporal_stability.physical_dataset_identity import (
    get_physical_dataset_identity,
)


PUBLIC_API = (
    "VerifiedRuntimeInputSupply",
    "supply_validated_physical_dataset",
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
