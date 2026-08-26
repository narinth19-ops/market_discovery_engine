import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "28-generation-3-explicit-preregistration-execution-value-resolution-rule.json"
)

SOURCE_AUTHORITY_IDENTITY = (
    "sha256:965363e4c1a44367e9198d33093b2dfbb15dbe94629e9760b26611a10d375466"
)

EXPECTED_FIELDS = {
    "position_sizing_magnitude",
    "timeout_maximum_holding_horizon",
}

EXPECTED_TRACK = "EXPLICIT_G3_PREREGISTRATION_VALUE_RESOLUTION"


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_explicit_preregistration_execution_value_resolution_rule_exists() -> None:
    assert PATH.exists()


def test_rule_binds_exact_frozen_choice_authority() -> None:
    d = _load(PATH)

    assert (
        d["source_explicit_preregistration_execution_choice_authority_identity"]
        == SOURCE_AUTHORITY_IDENTITY
    )


def test_exact_two_explicit_choice_fields_are_governed_once() -> None:
    d = _load(PATH)

    records = d["records"]
    assert len(records) == 2
    assert {r["execution_field"] for r in records} == EXPECTED_FIELDS


def test_both_fields_use_exact_explicit_preregistration_track() -> None:
    d = _load(PATH)

    assert all(
        r["resolution_track"] == EXPECTED_TRACK
        for r in d["records"]
    )


def test_resolution_rules_are_deterministic_and_result_free() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["deterministic_resolution_rule"]
        assert record["historical_outcomes_may_inform_resolution"] is False
        assert record["parameter_search_may_inform_resolution"] is False
        assert record["profitability_may_inform_resolution"] is False


def test_position_sizing_rule_requires_single_common_magnitude() -> None:
    d = _load(PATH)
    records = {r["execution_field"]: r for r in d["records"]}
    r = records["position_sizing_magnitude"]

    assert r["candidate_specific_value_allowed"] is False
    assert r["single_common_value_required"] is True
    assert r["direction_sign_excluded_from_this_field"] is True
    assert r["resolution_basis"] == "EX_ANTE_SCALE_CONVENTION"


def test_timeout_rule_requires_single_common_horizon() -> None:
    d = _load(PATH)
    records = {r["execution_field"]: r for r in d["records"]}
    r = records["timeout_maximum_holding_horizon"]

    assert r["candidate_specific_value_allowed"] is False
    assert r["single_common_value_required"] is True
    assert r["positive_integer_source_intervals_required"] is True
    assert r["resolution_basis"] == "EX_ANTE_HORIZON_CONVENTION"


def test_prior_generation_values_cannot_determine_resolution() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["generation2_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False


def test_rule_does_not_freeze_values() -> None:
    d = _load(PATH)

    assert d["execution_values_frozen_by_this_rule"] == 0

    for record in d["records"]:
        assert record["execution_value"] is None
        assert record["resolution_status"] == "UNRESOLVED"
        assert record["value_freeze_authorized"] is False


def test_cost_accounting_remains_outside_this_rule() -> None:
    d = _load(PATH)

    assert d["cost_accounting_governed_by_this_rule"] is False
    assert (
        d["cost_accounting_resolution"]
        == "EXTERNAL_MICROSTRUCTURE_VALUE_RESOLUTION"
    )


def test_exact_three_execution_fields_remain_unresolved() -> None:
    d = _load(PATH)

    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


def test_execution_and_historical_evaluation_remain_unauthorized() -> None:
    d = _load(PATH)

    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
