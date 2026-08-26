import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "16-generation-3-structural-execution-authority.json"
)

READINESS_PATH = Path(
    "docs/strategy-research/generation-3/"
    "15-generation-3-execution-value-freeze-readiness.json"
)

SPECIFICATION_PATH = Path(
    "docs/strategy-research/generation-3/"
    "14-generation-3-execution-authority-resolution-specification.json"
)


EXPECTED_STRUCTURAL_FIELDS = {
    "decision_timestamp",
    "deterministic_timestamp_ordering",
    "entry_price",
    "entry_timestamp",
    "missing_price_failure_behavior",
    "overlap_policy",
    "repeated_signal_policy",
    "same_bar_barrier_ordering",
    "simultaneous_event_ownership",
}


STRUCTURALLY_DETERMINED_FIELDS = {
    "decision_timestamp",
    "deterministic_timestamp_ordering",
    "missing_price_failure_behavior",
}


NON_UNIQUE_EXECUTION_CHOICE_FIELDS = {
    "entry_price",
    "entry_timestamp",
    "overlap_policy",
    "repeated_signal_policy",
    "same_bar_barrier_ordering",
    "simultaneous_event_ownership",
}


EXPECTED_STRUCTURAL_RATIONALE_CLASSES = {
    "decision_timestamp": "OBSERVABILITY_BOUNDARY",
    "deterministic_timestamp_ordering": "CANONICAL_CHRONOLOGY",
    "missing_price_failure_behavior": "FAIL_CLOSED_DATA_INTEGRITY",
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_structural_execution_authority_exists() -> None:
    assert PATH.exists()


def test_authority_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)
    readiness = _load(READINESS_PATH)
    specification = _load(SPECIFICATION_PATH)

    assert (
        d["source_readiness_identity"]
        == readiness["readiness_identity"]
    )
    assert (
        d["source_resolution_specification_identity"]
        == specification["resolution_specification_identity"]
    )


def test_exact_nine_structural_fields_are_adjudicated_once() -> None:
    d = _load(PATH)

    records = d["records"]
    fields = [r["execution_field"] for r in records]

    assert len(records) == 9
    assert len(fields) == len(set(fields))
    assert set(fields) == EXPECTED_STRUCTURAL_FIELDS


def test_only_three_fields_have_uniquely_determined_structural_authority() -> None:
    d = _load(PATH)

    established = {
        r["execution_field"]
        for r in d["records"]
        if r["structural_authority_status"]
        == "ESTABLISHED"
    }

    assert established == STRUCTURALLY_DETERMINED_FIELDS

    assert d["structural_authority_established_field_count"] == 3
    assert d["non_unique_execution_choice_field_count"] == 6


def test_structural_rationale_classes_are_exact() -> None:
    d = _load(PATH)

    by_field = {
        r["execution_field"]: r
        for r in d["records"]
    }

    for field, rationale_class in (
        EXPECTED_STRUCTURAL_RATIONALE_CLASSES.items()
    ):
        record = by_field[field]

        assert record["structural_authority_status"] == "ESTABLISHED"
        assert record["structural_rationale_class"] == rationale_class
        assert record["additional_g3_choice_required"] is False


def test_six_non_unique_fields_remain_explicit_g3_choices() -> None:
    d = _load(PATH)

    by_field = {
        r["execution_field"]: r
        for r in d["records"]
    }

    for field in NON_UNIQUE_EXECUTION_CHOICE_FIELDS:
        record = by_field[field]

        assert (
            record["structural_authority_status"]
            == "NOT_UNIQUELY_DETERMINED"
        )
        assert record["structural_rationale_class"] is None
        assert record["additional_g3_choice_required"] is True


def test_prior_generation_and_implementation_defaults_are_not_authority() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False

    for record in d["records"]:
        assert record["uses_generation1_execution_precedent"] is False
        assert record["uses_implementation_default"] is False


def test_structural_authority_does_not_freeze_execution_values() -> None:
    d = _load(PATH)

    assert d["execution_values_assigned"] is False
    assert d["frozen_execution_value_count"] == 0
    assert d["execution_assignment_authorized"] is False

    for record in d["records"]:
        assert record["execution_value"] is None
        assert record["execution_value_frozen"] is False


def test_structural_authority_is_not_historical_evidence() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["generation1_strategy_outcomes_used"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"


def test_unresolved_value_freeze_remains_fail_closed() -> None:
    d = _load(PATH)

    assert d["validation_mode"] == "FAIL_CLOSED"
    assert d["execution_value_freeze_authorized"] is False
    assert d["all_execution_values_must_be_frozen_before_execution"] is True
