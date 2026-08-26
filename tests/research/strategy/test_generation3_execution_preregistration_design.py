import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "11-generation-3-execution-preregistration-design.json"
)

SOURCE = Path(
    "docs/strategy-research/generation-3/"
    "10-generation-3-execution-authority-source-classification.json"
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

REQUIRED_SELECTION_RULES = {
    "RESULT_FREE",
    "SINGLE_VALUE_BEFORE_EVALUATION",
    "NO_IMPLEMENTATION_DEFAULT_INHERITANCE",
    "NO_PRIOR_GENERATION_EXECUTION_INHERITANCE",
    "NO_PARAMETER_SEARCH",
    "NO_OUTCOME_COMPARISON",
    "FAIL_CLOSED_IF_UNRESOLVED",
}

def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())

def test_preregistration_design_exists() -> None:
    assert PATH.exists()

def test_design_binds_exact_authority_classification() -> None:
    d = _load(PATH)
    source = _load(SOURCE)

    assert (
        d["source_execution_authority_classification_identity"]
        == source["classification_identity"]
    )

def test_exact_12_fields_require_preregistration() -> None:
    d = _load(PATH)

    observed = {
        record["execution_field"]
        for record in d["records"]
    }

    assert observed == EXPECTED_FIELDS
    assert len(d["records"]) == 12

def test_design_does_not_assign_execution_values() -> None:
    d = _load(PATH)

    assert d["preregistration_status"] == "DESIGN_FROZEN_VALUES_UNASSIGNED"

    for record in d["records"]:
        assert record["selection_status"] == "UNRESOLVED"
        assert record["selected_value"] is None
        assert record["execution_authorized"] is False

def test_selection_rules_are_result_free_and_exact() -> None:
    d = _load(PATH)

    assert set(d["selection_rules"]) == REQUIRED_SELECTION_RULES
    assert d["historical_outcome_evidence_used"] is False
    assert d["generation1_strategy_outcomes_used"] is False

def test_each_field_requires_one_pre_evaluation_value() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["required_resolution_cardinality"] == 1
        assert record["multiple_alternatives_allowed"] is False
        assert record["post_evaluation_change_allowed"] is False

def test_unresolved_fields_fail_closed() -> None:
    d = _load(PATH)

    assert d["unresolved_field_behavior"] == "FAIL_CLOSED"
    assert d["execution_assignment_authorized"] is False
    assert d["historical_evaluation_authorized"] is False

def test_direction_dependent_execution_remains_separate() -> None:
    d = _load(PATH)

    assert d["direction_dependent_execution_authorized"] is False
    assert (
        d["direction_dependent_execution_resolution"]
        == "REQUIRES_RESOLVED_DIRECTION_FIRST"
    )

def test_generation3_evaluation_remains_unauthorized() -> None:
    d = _load(PATH)

    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
