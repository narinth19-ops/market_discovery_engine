from __future__ import annotations

import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "31-generation-3-explicit-execution-numerical-authority-adjudication.json"
)

EXPECTED_FIELDS = {
    "position_sizing_magnitude",
    "timeout_maximum_holding_horizon",
}

EXPECTED_P30 = (
    "sha256:"
    "463283559c8efb9ff5995e440cbf7548530b96ae66b5d1607a98121acebdf2b1"
)

EXPECTED_P29 = (
    "sha256:"
    "53ee18632864e3e6416c8808bc4d64754f294030ef8d687fa88a675a0baa8684"
)

EXPECTED_P28 = (
    "sha256:"
    "d39456c7cb8c2ba475af1ab41cf670b329d331954104cea07820f1f85b7635f1"
)


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def _records(d: dict) -> dict[str, dict]:
    records = d["records"]
    assert len(records) == 2

    indexed = {
        record["execution_field"]: record
        for record in records
    }

    assert set(indexed) == EXPECTED_FIELDS
    return indexed


def test_numerical_authority_adjudication_exists() -> None:
    assert PATH.exists()


def test_adjudication_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)

    assert (
        d["source_scientific_rationale_authority_identity"]
        == EXPECTED_P30
    )
    assert (
        d["source_explicit_preregistration_value_selection_authority_identity"]
        == EXPECTED_P29
    )
    assert (
        d["source_explicit_preregistration_execution_value_resolution_rule_identity"]
        == EXPECTED_P28
    )


def test_exact_two_numerical_authority_fields_are_adjudicated_once() -> None:
    d = _load(PATH)

    assert len(d["records"]) == 2
    assert {
        record["execution_field"]
        for record in d["records"]
    } == EXPECTED_FIELDS


def test_position_sizing_numerical_authority_is_absent() -> None:
    r = _records(_load(PATH))["position_sizing_magnitude"]

    assert (
        r["required_rationale_class"]
        == "GENERATION3_NATIVE_SCALE_RATIONALE"
    )
    assert (
        r["numerical_authority_status"]
        == "INSUFFICIENT_NUMERICAL_AUTHORITY"
    )
    assert r["numerical_value_available"] is False
    assert r["selected_value"] is None
    assert r["value_freeze_authorized"] is False


def test_timeout_numerical_authority_is_absent() -> None:
    r = _records(_load(PATH))["timeout_maximum_holding_horizon"]

    assert (
        r["required_rationale_class"]
        == "GENERATION3_NATIVE_ECONOMIC_HORIZON_RATIONALE"
    )
    assert (
        r["numerical_authority_status"]
        == "INSUFFICIENT_NUMERICAL_AUTHORITY"
    )
    assert r["conceptual_horizon_authority_available"] is True
    assert r["numerical_horizon_authority_available"] is False
    assert r["numerical_value_available"] is False
    assert r["selected_value"] is None
    assert r["value_freeze_authorized"] is False


def test_adjudication_does_not_promote_prior_generation_numbers() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["generation2_execution_precedent_used_as_authority"] is False

    assert (
        d["generation1_timeout_horizon_reference"]
        == "10_SOURCE_BARS"
    )
    assert (
        d["generation2_target_risk_fraction_reference"]
        == "0.001"
    )

    assert d["prior_generation_values_are_reference_only"] is True


def test_historical_results_cannot_create_numerical_authority() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["historical_outcomes_may_supply_numerical_authority"] is False
    assert d["profitability_conditioned_selection_allowed"] is False
    assert d["parameter_search_used"] is False
    assert d["parameter_search_may_supply_numerical_authority"] is False


def test_implementation_defaults_cannot_create_numerical_authority() -> None:
    d = _load(PATH)

    assert d["implementation_defaults_used_as_authority"] is False
    assert d["implementation_defaults_may_supply_numerical_authority"] is False


def test_missing_numerical_authority_is_fail_closed() -> None:
    d = _load(PATH)

    assert d["numerical_authority_adjudication_status"] == (
        "FAIL_CLOSED_INSUFFICIENT_NUMERICAL_AUTHORITY"
    )
    assert d["explicit_execution_value_freeze_authorized"] is False
    assert d["execution_values_frozen_by_this_adjudication"] == 0


def test_both_explicit_values_remain_unselected() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["selected_value"] is None
        assert record["execution_value_selected"] is False
        assert record["execution_value_frozen"] is False


def test_cost_accounting_remains_independently_unresolved() -> None:
    d = _load(PATH)

    assert d["cost_accounting_resolution_status"] == "UNRESOLVED"
    assert (
        d["cost_accounting_authority_class"]
        == "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"
    )
    assert d["cost_accounting_value_frozen"] is False


def test_exact_three_execution_fields_remain_unresolved() -> None:
    d = _load(PATH)

    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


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
