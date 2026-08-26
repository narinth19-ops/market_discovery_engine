from __future__ import annotations

import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "30-generation-3-explicit-execution-value-scientific-rationale-authority.json"
)

EXPECTED_SELECTION_AUTHORITY_IDENTITY = (
    "sha256:53ee18632864e3e6416c8808bc4d64754f294030ef8d687fa88a675a0baa8684"
)
EXPECTED_RESOLUTION_RULE_IDENTITY = (
    "sha256:d39456c7cb8c2ba475af1ab41cf670b329d331954104cea07820f1f85b7635f1"
)
EXPECTED_CHOICE_AUTHORITY_IDENTITY = (
    "sha256:965363e4c1a44367e9198d33093b2dfbb15dbe94629e9760b26611a10d375466"
)

EXPECTED_FIELDS = {
    "position_sizing_magnitude",
    "timeout_maximum_holding_horizon",
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def _records(d: dict) -> dict[str, dict]:
    records = d["records"]
    assert len(records) == len(EXPECTED_FIELDS)
    indexed = {r["execution_field"]: r for r in records}
    assert set(indexed) == EXPECTED_FIELDS
    return indexed


def test_scientific_rationale_authority_exists() -> None:
    assert PATH.exists()


def test_authority_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)

    assert (
        d["source_explicit_preregistration_value_selection_authority_identity"]
        == EXPECTED_SELECTION_AUTHORITY_IDENTITY
    )
    assert (
        d["source_explicit_preregistration_execution_value_resolution_rule_identity"]
        == EXPECTED_RESOLUTION_RULE_IDENTITY
    )
    assert (
        d["source_explicit_preregistration_execution_choice_authority_identity"]
        == EXPECTED_CHOICE_AUTHORITY_IDENTITY
    )


def test_exact_two_explicit_execution_fields_are_governed() -> None:
    d = _load(PATH)
    records = _records(d)

    assert set(records) == EXPECTED_FIELDS
    assert d["scientific_rationale_field_count"] == 2


def test_position_sizing_requires_generation3_native_ex_ante_scale_rationale() -> None:
    r = _records(_load(PATH))["position_sizing_magnitude"]

    assert r["resolution_basis"] == "EX_ANTE_SCALE_CONVENTION"
    assert r["required_rationale_class"] == "GENERATION3_NATIVE_SCALE_RATIONALE"
    assert r["common_family_value_required"] is True
    assert r["positive_value_required"] is True
    assert r["candidate_specific_value_allowed"] is False


def test_position_sizing_has_no_current_numerical_authority() -> None:
    r = _records(_load(PATH))["position_sizing_magnitude"]

    assert r["current_rationale_state"] == "INSUFFICIENT_NUMERICAL_AUTHORITY"
    assert r["selected_value"] is None
    assert r["value_freeze_authorized"] is False
    assert r["generation2_target_risk_fraction_is_authority"] is False


def test_timeout_requires_generation3_native_economic_horizon_rationale() -> None:
    r = _records(_load(PATH))["timeout_maximum_holding_horizon"]

    assert r["resolution_basis"] == "EX_ANTE_HORIZON_CONVENTION"
    assert r["required_rationale_class"] == "GENERATION3_NATIVE_ECONOMIC_HORIZON_RATIONALE"
    assert r["common_family_value_required"] is True
    assert r["positive_integer_source_intervals_required"] is True
    assert r["candidate_specific_value_allowed"] is False


def test_timeout_has_conceptual_but_not_numerical_horizon_authority() -> None:
    r = _records(_load(PATH))["timeout_maximum_holding_horizon"]

    assert r["economic_horizon_concept_exists"] is True
    assert r["current_rationale_state"] == "INSUFFICIENT_NUMERICAL_AUTHORITY"
    assert r["selected_value"] is None
    assert r["value_freeze_authorized"] is False
    assert r["generation1_ten_bar_horizon_is_authority"] is False


def test_prior_generation_values_are_contamination_references_only() -> None:
    d = _load(PATH)

    refs = d["known_contamination_references"]

    assert refs["generation2_target_risk_fraction"] == "0.001"
    assert refs["generation2_target_risk_fraction_authoritative_for_g3"] is False
    assert refs["generation1_maximum_holding_bars"] == 10
    assert refs["generation1_maximum_holding_bars_authoritative_for_g3"] is False


def test_historical_results_cannot_supply_missing_scientific_rationale() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["historical_outcome_comparison_allowed"] is False
    assert d["parameter_search_used"] is False
    assert d["parameter_search_allowed"] is False
    assert d["profitability_conditioned_selection_allowed"] is False


def test_prior_generation_and_implementation_defaults_are_non_authoritative() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["generation2_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False


def test_no_execution_values_are_frozen_by_scientific_rationale_authority() -> None:
    d = _load(PATH)

    assert d["execution_values_frozen_by_this_authority"] == 0
    assert d["explicit_execution_values_selected"] is False
    assert d["remaining_unresolved_execution_field_count"] == 3


def test_cost_accounting_remains_external_and_independently_unresolved() -> None:
    d = _load(PATH)

    assert d["cost_accounting_in_scope"] is False
    assert (
        d["cost_accounting_resolution"]
        == "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY_REQUIRED"
    )
    assert d["cost_accounting_resolved"] is False


def test_direction_dependent_execution_remains_separate() -> None:
    d = _load(PATH)

    assert d["direction_dependent_execution_authorized"] is False
    assert (
        d["direction_dependent_execution_resolution"]
        == "REQUIRES_RESOLVED_DIRECTION_FIRST"
    )


def test_execution_and_historical_evaluation_remain_fail_closed() -> None:
    d = _load(PATH)

    assert d["validation_mode"] == "FAIL_CLOSED"
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
