import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "12-generation-3-execution-resolution-policy.json"
)

SOURCE = Path(
    "docs/strategy-research/generation-3/"
    "11-generation-3-execution-preregistration-design.json"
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

ALLOWED_AUTHORITY_CLASSES = {
    "MECHANISTIC_MARKET_SEMANTICS",
    "DATA_AVAILABILITY_CONSTRAINT",
    "EXECUTION_FEASIBILITY_CONSTRAINT",
    "RESEARCH_INTEGRITY_CONSTRAINT",
    "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY",
    "EXPLICIT_NEW_G3_PREREGISTRATION_CHOICE",
}

PROHIBITED_AUTHORITY_CLASSES = {
    "IMPLEMENTATION_DEFAULT",
    "GENERATION_1_EXECUTION_PRECEDENT",
    "GENERATION_2_EXECUTION_PRECEDENT",
    "HISTORICAL_OUTCOME_EVIDENCE",
    "PNL_COMPARISON",
    "PARAMETER_SEARCH",
}

def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())

def test_resolution_policy_exists() -> None:
    assert PATH.exists()

def test_policy_binds_exact_preregistration_design() -> None:
    d = _load(PATH)
    source = _load(SOURCE)

    assert (
        d["source_preregistration_design_identity"]
        == source["preregistration_design_identity"]
    )

def test_exact_12_fields_are_governed() -> None:
    d = _load(PATH)

    observed = {
        record["execution_field"]
        for record in d["records"]
    }

    assert observed == EXPECTED_FIELDS
    assert len(d["records"]) == 12

def test_allowed_authority_classes_are_explicit() -> None:
    d = _load(PATH)

    assert set(d["allowed_authority_classes"]) == ALLOWED_AUTHORITY_CLASSES

def test_prohibited_authority_classes_are_explicit() -> None:
    d = _load(PATH)

    assert (
        set(d["prohibited_authority_classes"])
        == PROHIBITED_AUTHORITY_CLASSES
    )

def test_no_field_is_resolved_by_this_policy() -> None:
    d = _load(PATH)

    assert d["resolution_status"] == "POLICY_FROZEN_VALUES_UNASSIGNED"

    for record in d["records"]:
        assert record["resolution_status"] == "UNRESOLVED"
        assert record["selected_value"] is None
        assert record["selected_authority_class"] is None
        assert record["execution_authorized"] is False

def test_resolution_requires_single_pre_evaluation_authority() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["required_authority_cardinality"] == 1
        assert record["multiple_competing_authorities_allowed"] is False
        assert record["post_evaluation_resolution_allowed"] is False

def test_result_free_guards_remain_closed() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["generation1_strategy_outcomes_used"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"

def test_unresolved_fields_fail_closed() -> None:
    d = _load(PATH)

    assert d["unresolved_field_behavior"] == "FAIL_CLOSED"
    assert d["all_12_fields_must_resolve_before_execution"] is True
