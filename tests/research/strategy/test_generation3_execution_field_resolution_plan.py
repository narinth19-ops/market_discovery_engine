import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "13-generation-3-execution-field-resolution-plan.json"
)

SOURCE = Path(
    "docs/strategy-research/generation-3/"
    "12-generation-3-execution-resolution-policy.json"
)

EXPECTED_FIELDS = {
    "decision_timestamp",
    "entry_timestamp",
    "entry_price",
    "timeout_maximum_holding_horizon",
    "same_bar_barrier_ordering",
    "repeated_signal_policy",
    "overlap_policy",
    "position_sizing_magnitude",
    "cost_accounting",
    "missing_price_failure_behavior",
    "simultaneous_event_ownership",
    "deterministic_timestamp_ordering",
}

ALLOWED_CLASSES = {
    "MECHANISTIC_MARKET_SEMANTICS",
    "DATA_AVAILABILITY_CONSTRAINT",
    "EXECUTION_FEASIBILITY_CONSTRAINT",
    "RESEARCH_INTEGRITY_CONSTRAINT",
    "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY",
    "EXPLICIT_NEW_G3_PREREGISTRATION_CHOICE",
}

def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())

def test_resolution_plan_exists() -> None:
    assert PATH.exists()

def test_plan_binds_exact_resolution_policy() -> None:
    d = _load(PATH)
    source = _load(SOURCE)

    assert (
        d["source_resolution_policy_identity"]
        == source["resolution_policy_identity"]
    )

def test_exact_12_fields_are_planned() -> None:
    d = _load(PATH)

    observed = {
        r["execution_field"]
        for r in d["records"]
    }

    assert observed == EXPECTED_FIELDS
    assert len(d["records"]) == 12

def test_each_field_has_exactly_one_planned_authority_class() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["planned_authority_class"] in ALLOWED_CLASSES
        assert record["authority_class_cardinality"] == 1

def test_plan_does_not_resolve_values() -> None:
    d = _load(PATH)

    assert d["plan_status"] == "FROZEN_AUTHORITY_PATHS_VALUES_UNASSIGNED"

    for record in d["records"]:
        assert record["selected_value"] is None
        assert record["resolution_status"] == "UNRESOLVED"
        assert record["execution_authorized"] is False

def test_no_prohibited_authority_path_is_used() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["uses_implementation_default"] is False
        assert record["uses_prior_generation_execution"] is False
        assert record["uses_historical_outcomes"] is False
        assert record["uses_parameter_search"] is False

def test_result_free_guards_remain_closed() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"

def test_all_fields_remain_fail_closed_until_value_freeze() -> None:
    d = _load(PATH)

    assert d["resolved_field_count"] == 0
    assert d["unresolved_field_count"] == 12
    assert d["all_fields_must_resolve_before_execution"] is True
