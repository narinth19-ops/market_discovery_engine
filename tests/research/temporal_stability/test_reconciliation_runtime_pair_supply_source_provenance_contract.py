"""Semantic contract for runtime-pair supply source provenance."""

from __future__ import annotations

from dataclasses import replace
import importlib
import inspect

import pytest

from src.research.temporal_stability.runtime_observations import (
    RuntimeObservationValidationError,
    validate_independent_runtime_observation_pair,
    validate_runtime_package_observation,
)
from tests.research.temporal_stability.test_attested_reconciliation_execution_plan import (
    _build as build_attested_execution_plan,
)
from tests.research.temporal_stability.test_runtime_observations import (
    _authority,
    _entry,
    _identity,
    _valid_runtime_pair_members,
)


SUPPLY_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_runtime_input_supply"
)
PAIR_HANDOFF_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_runtime_observation_pair_handoff"
)
SUPPLY_HANDOFF_MODULE = (
    "src.research.temporal_stability."
    "reconciliation_runtime_input_supply_handoff"
)


def _supply_module():
    return importlib.import_module(SUPPLY_MODULE)


def _pair():
    return validate_independent_runtime_observation_pair(
        *_valid_runtime_pair_members()
    )


def _supply(source_id: str = "S08"):
    node_id = {
        "S08": "n01_load_comparative_snapshot",
        "S09": "n02_load_comparative_snapshot",
    }[source_id]
    return _supply_module().supply_validated_runtime_observation_pair(
        plan=build_attested_execution_plan(),
        reconciliation_id="RECON_010",
        consumer_node_id=node_id,
        input_ordinal=1,
        pair=_pair(),
    )


def _alternate_pair(position: str):
    baseline, rerun = _valid_runtime_pair_members()
    inventory = baseline.authority.expected_inventory
    if position == "baseline":
        authority = _authority(
            "S08",
            expected_inventory=inventory,
            execution_identity=_identity("alternate-baseline-execution"),
        )
        baseline = replace(baseline, authority=authority)
    else:
        authority = _authority(
            "S09",
            expected_inventory=inventory,
            execution_identity=_identity("alternate-rerun-execution"),
            package_instance_identity=_identity("alternate-rerun-package"),
            generation_provenance_identity=_identity("alternate-rerun-generation"),
            operational_root_fingerprint="alternate-rerun-root",
        )
        rerun = replace(rerun, authority=authority)
    return validate_independent_runtime_observation_pair(baseline, rerun)


def test_canonical_s08_s09_pair_succeeds() -> None:
    pair = _pair()

    assert pair.baseline.source_id == "S08"
    assert pair.independent_rerun.source_id == "S09"
    assert pair.baseline.authority.source_id == "S08"
    assert pair.independent_rerun.authority.source_id == "S09"


def test_observation_authority_source_disagreement_cannot_enter_pair() -> None:
    baseline, rerun = _valid_runtime_pair_members()
    mismatched = replace(baseline, authority=rerun.authority)

    with pytest.raises(RuntimeObservationValidationError):
        validate_runtime_package_observation(mismatched)
    with pytest.raises(RuntimeObservationValidationError):
        validate_independent_runtime_observation_pair(mismatched, rerun)


def test_s08_authority_cannot_replace_s09_pair_authority() -> None:
    baseline, rerun = _valid_runtime_pair_members()
    substituted = replace(rerun, authority=baseline.authority)

    with pytest.raises(RuntimeObservationValidationError):
        validate_independent_runtime_observation_pair(baseline, substituted)


def test_s09_authority_cannot_replace_s08_pair_authority() -> None:
    baseline, rerun = _valid_runtime_pair_members()
    substituted = replace(baseline, authority=rerun.authority)

    with pytest.raises(RuntimeObservationValidationError):
        validate_independent_runtime_observation_pair(substituted, rerun)


@pytest.mark.parametrize("position", ("baseline", "rerun"))
def test_pair_value_identity_is_sensitive_to_member_authority_identity(
    position: str,
) -> None:
    module = _supply_module()
    original = _pair()
    alternate = _alternate_pair(position)

    assert (
        module._runtime_pair_value_identity(original)
        != module._runtime_pair_value_identity(alternate)
    )


@pytest.mark.parametrize("position", ("baseline", "rerun"))
def test_pair_rejects_member_source_id_substitution_upstream(
    position: str,
) -> None:
    baseline, rerun = _valid_runtime_pair_members()
    if position == "baseline":
        baseline = replace(baseline, source_id="S09")
    else:
        rerun = replace(rerun, source_id="S08")

    with pytest.raises(RuntimeObservationValidationError):
        validate_independent_runtime_observation_pair(baseline, rerun)


def test_pair_member_order_is_not_canonicalized() -> None:
    baseline, rerun = _valid_runtime_pair_members()

    with pytest.raises(RuntimeObservationValidationError):
        validate_independent_runtime_observation_pair(rerun, baseline)


def test_pair_value_identity_changes_with_canonical_package_tree() -> None:
    module = _supply_module()
    original = _pair()
    baseline, rerun = _valid_runtime_pair_members()
    alternate_entry = _entry(content=b"alternate")
    alternate = validate_independent_runtime_observation_pair(
        replace(baseline, entries=(alternate_entry,)),
        replace(rerun, entries=(alternate_entry,)),
    )

    assert (
        module._runtime_pair_value_identity(original)
        != module._runtime_pair_value_identity(alternate)
    )


def test_supply_rejects_forged_well_formed_pair_value_identity() -> None:
    module = _supply_module()
    supply = _supply()
    values = vars(supply) | {"value_identity": "sha256:" + "0" * 64}

    with pytest.raises(
        ValueError,
        match="value_identity does not match runtime observation pair",
    ):
        module.VerifiedRuntimeInputSupply(
            **values,
            _token=module._SUPPLY_TOKEN,
        )


def test_supply_rejects_forged_well_formed_supply_identity() -> None:
    module = _supply_module()
    supply = _supply()
    values = vars(supply) | {"supply_identity": "sha256:" + "0" * 64}

    with pytest.raises(ValueError, match="supply_identity mismatch"):
        module.VerifiedRuntimeInputSupply(
            **values,
            _token=module._SUPPLY_TOKEN,
        )


def test_canonical_supply_preserves_exact_validated_pair() -> None:
    module = _supply_module()
    pair = _pair()
    supply = module.supply_validated_runtime_observation_pair(
        plan=build_attested_execution_plan(),
        reconciliation_id="RECON_010",
        consumer_node_id="n01_load_comparative_snapshot",
        input_ordinal=1,
        pair=pair,
    )

    assert supply.value is pair


def test_source_binding_identity_remains_part_of_supply_identity() -> None:
    baseline = _supply("S08")
    rerun = _supply("S09")

    assert baseline.value_identity == rerun.value_identity
    assert baseline.source_binding_identity != rerun.source_binding_identity
    assert baseline.supply_identity != rerun.supply_identity


def test_handoffs_do_not_own_source_provenance_or_identity_logic() -> None:
    pair_handoff = inspect.getsource(importlib.import_module(PAIR_HANDOFF_MODULE))
    supply_handoff = inspect.getsource(importlib.import_module(SUPPLY_HANDOFF_MODULE))

    forbidden = (
        "_runtime_pair_value_identity(",
        "_runtime_authority_identity(",
        "validate_runtime_package_observation(",
        "source_binding_identity",
        ".authority.source_id",
    )
    assert all(token not in pair_handoff for token in forbidden)
    assert all(token not in supply_handoff for token in forbidden)
