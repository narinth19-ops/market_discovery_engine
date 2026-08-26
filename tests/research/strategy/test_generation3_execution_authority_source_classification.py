import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "10-generation-3-execution-authority-source-classification.json"
)

ADJUDICATION_PATH = Path(
    "docs/strategy-research/generation-3/"
    "09-generation-3-direction-independent-execution-adjudication.json"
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

PROHIBITED_AUTHORITY_CLASSES = {
    "IMPLEMENTATION_DEFAULT",
    "GENERATION_1_EXECUTION_PRECEDENT",
    "GENERATION_2_EXECUTION_PRECEDENT",
    "HISTORICAL_OUTCOME_EVIDENCE",
}

def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())

def test_authority_source_classification_exists() -> None:
    assert PATH.exists()

def test_classification_binds_exact_prior_adjudication() -> None:
    d = _load(PATH)
    adjudication = _load(ADJUDICATION_PATH)

    assert (
        d["source_direction_independent_adjudication_identity"]
        == adjudication["adjudication_identity"]
    )

def test_exact_12_fields_are_classified() -> None:
    d = _load(PATH)

    observed = {
        record["execution_field"]
        for record in d["records"]
    }

    assert observed == EXPECTED_FIELDS
    assert len(d["records"]) == 12

def test_no_existing_source_is_promoted_to_generation3_authority() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["resolution_status"] == "UNRESOLVED"
        assert record["assigned_value"] is None
        assert record["execution_authorized"] is False
        assert record["authority_classification"] == (
            "REQUIRES_NEW_G3_PREREGISTRATION"
        )

def test_implementation_and_prior_generation_precedent_are_reference_only() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert (
            set(record["prohibited_authority_sources"])
            == PROHIBITED_AUTHORITY_CLASSES
        )

def test_no_structural_authority_has_been_established() -> None:
    d = _load(PATH)

    assert d["structurally_resolvable_field_count"] == 0
    assert d["new_preregistration_required_field_count"] == 12
    assert d["unresolved_field_count"] == 12

def test_result_free_guard_remains_closed() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["generation1_strategy_outcomes_used"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
