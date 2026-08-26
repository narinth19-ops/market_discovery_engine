import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "09-generation-3-direction-independent-execution-adjudication.json"
)

SCHEMA_PATH = Path(
    "docs/strategy-research/generation-3/"
    "08-generation-3-execution-assignment-schema.json"
)

EXPECTED_FIELDS = {
    "cost_accounting",
    "decision_timestamp",
    "deterministic_timestamp_ordering",
    "entry_price",
    "entry_timestamp",
    "missing_price_failure_behavior",
    "overlap_policy",
    "position_sizing_magnitude",
    "repeated_signal_policy",
    "same_bar_barrier_ordering",
    "simultaneous_event_ownership",
    "timeout_maximum_holding_horizon",
}

ALLOWED_STATUSES = {
    "RESOLVED",
    "UNRESOLVED",
}

PROHIBITED_AUTHORITY_TYPES = {
    "GENERATION_1_INHERITANCE",
    "IMPLEMENTATION_DEFAULT",
    "OBSERVED_GENERATION_1_OUTCOME",
    "OBSERVED_GENERATION_3_OUTCOME",
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_adjudication_exists() -> None:
    assert PATH.exists()


def test_adjudication_is_result_free() -> None:
    d = _load(PATH)

    assert d["adjudication_status"] == "FROZEN"
    assert d["historical_outcome_evidence_used"] is False
    assert d["generation1_strategy_outcomes_used"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"


def test_adjudication_binds_exact_execution_schema() -> None:
    d = _load(PATH)
    schema = _load(SCHEMA_PATH)

    assert d["source_execution_assignment_schema_identity"] == (
        schema["schema_identity"]
    )


def test_exact_12_direction_independent_fields_are_adjudicated() -> None:
    d = _load(PATH)

    records = d["records"]
    fields = [record["execution_field"] for record in records]

    assert len(records) == 12
    assert len(fields) == len(set(fields))
    assert set(fields) == EXPECTED_FIELDS


def test_every_field_has_explicit_authority_disposition() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["resolution_status"] in ALLOWED_STATUSES
        assert isinstance(record["authority_basis"], str)
        assert record["authority_basis"]
        assert isinstance(record["authority_type"], str)
        assert record["authority_type"]


def test_implementation_defaults_cannot_become_scientific_authority() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["authority_type"] not in PROHIBITED_AUTHORITY_TYPES


def test_resolved_fields_require_explicit_external_or_structural_authority() -> None:
    d = _load(PATH)

    for record in d["records"]:
        if record["resolution_status"] == "RESOLVED":
            assert record["authority_type"] in {
                "STRUCTURAL_MARKET_OBSERVABILITY",
                "SCIENTIFIC_FAIL_CLOSED_RULE",
                "EXTERNAL_EXECUTION_CONVENTION",
                "GENERATION_3_PREREGISTERED_RULE",
            }
            assert record["assigned_value"] is not None
            assert record["source_authority"]


def test_unresolved_fields_have_no_assigned_value() -> None:
    d = _load(PATH)

    for record in d["records"]:
        if record["resolution_status"] == "UNRESOLVED":
            assert record["assigned_value"] is None
            assert record["execution_authorized"] is False


def test_direction_dependent_execution_remains_blocked() -> None:
    d = _load(PATH)

    assert d["direction_dependent_execution_authorized"] is False


def test_adjudication_does_not_authorize_execution() -> None:
    d = _load(PATH)

    assert d["execution_assignment_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
