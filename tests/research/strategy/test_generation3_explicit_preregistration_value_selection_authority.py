from __future__ import annotations

import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "29-generation-3-explicit-preregistration-value-selection-authority.json"
)

CHOICE_AUTHORITY_IDENTITY = (
    "sha256:965363e4c1a44367e9198d33093b2dfbb15dbe94629e9760b26611a10d375466"
)
RESOLUTION_RULE_IDENTITY = (
    "sha256:d39456c7cb8c2ba475af1ab41cf670b329d331954104cea07820f1f85b7635f1"
)
COST_AUTHORITY_IDENTITY = (
    "sha256:46693198c44c960bee798606b4347b6db8fc2e669b43eb023e308af6eb3f8709"
)


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def _records(d: dict) -> dict[str, dict]:
    return {r["execution_field"]: r for r in d["records"]}


def test_explicit_preregistration_value_selection_authority_exists() -> None:
    assert PATH.exists()


def test_authority_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)

    assert (
        d["source_explicit_preregistration_execution_choice_authority_identity"]
        == CHOICE_AUTHORITY_IDENTITY
    )
    assert (
        d["source_explicit_preregistration_execution_value_resolution_rule_identity"]
        == RESOLUTION_RULE_IDENTITY
    )
    assert (
        d["source_external_microstructure_cost_authority_identity"]
        == COST_AUTHORITY_IDENTITY
    )


def test_exact_two_explicit_value_selection_fields_are_governed() -> None:
    d = _load(PATH)
    records = _records(d)

    assert set(records) == {
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
    }
    assert len(d["records"]) == 2


def test_position_sizing_selection_basis_is_ex_ante_scale_only() -> None:
    r = _records(_load(PATH))["position_sizing_magnitude"]

    assert r["selection_basis"] == "EX_ANTE_SCALE_CONVENTION"
    assert r["single_common_value_required"] is True
    assert r["positive_value_required"] is True
    assert r["candidate_specific_values_allowed"] is False
    assert r["direction_sign_included"] is False


def test_timeout_selection_basis_is_ex_ante_temporal_only() -> None:
    r = _records(_load(PATH))["timeout_maximum_holding_horizon"]

    assert r["selection_basis"] == "EX_ANTE_HORIZON_CONVENTION"
    assert r["single_common_value_required"] is True
    assert r["positive_integer_source_intervals_required"] is True
    assert r["candidate_specific_values_allowed"] is False


def test_selection_must_be_declared_before_historical_evaluation() -> None:
    d = _load(PATH)

    for r in d["records"]:
        assert r["pre_evaluation_selection_required"] is True
        assert r["selection_status"] == "NOT_YET_SELECTED"
        assert r["selected_value"] is None


def test_prior_generation_values_are_explicitly_non_authoritative() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["generation2_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False

    for r in d["records"]:
        assert r["prior_generation_value_may_determine_selection"] is False
        assert r["implementation_default_may_determine_selection"] is False


def test_historical_outcomes_and_parameter_search_are_prohibited() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["parameter_search_used"] is False
    assert d["profitability_comparison_allowed"] is False
    assert d["historical_strategy_outcome_inspection_allowed"] is False

    for r in d["records"]:
        assert r["historical_outcomes_may_inform_selection"] is False
        assert r["parameter_search_may_inform_selection"] is False


def test_known_prior_values_are_contamination_references_only() -> None:
    d = _load(PATH)

    refs = d["known_non_authoritative_reference_values"]

    assert refs["generation2_target_risk_fraction"] == "0.001"
    assert refs["generation1_timeout_source_intervals"] == 10
    assert refs["reference_values_may_be_promoted_without_new_authority"] is False


def test_cost_accounting_remains_outside_this_authority() -> None:
    d = _load(PATH)

    assert d["cost_accounting_governed_by_this_authority"] is False
    assert d["cost_accounting_resolution_status"] == "UNRESOLVED"
    assert d["external_microstructure_authority_still_required"] is True


def test_no_execution_values_are_frozen_by_this_authority() -> None:
    d = _load(PATH)

    assert d["execution_values_frozen_by_this_authority"] == 0
    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


def test_execution_and_historical_evaluation_remain_fail_closed() -> None:
    d = _load(PATH)

    assert d["validation_mode"] == "FAIL_CLOSED"
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["direction_dependent_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
