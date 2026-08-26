import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "20-generation-3-execution-feasibility-authority.json"
)

CLASSIFICATION_PATH = Path(
    "docs/strategy-research/generation-3/"
    "19-generation-3-remaining-execution-choice-classification.json"
)

STRUCTURAL_FREEZE_PATH = Path(
    "docs/strategy-research/generation-3/"
    "18-generation-3-structural-execution-value-freeze.json"
)

EXPECTED_FIELDS = {
    "entry_timestamp",
    "entry_price",
}

EXPECTED_FEASIBILITY_RULES = {
    "entry_timestamp": (
        "IMMEDIATE_NEXT_CANONICAL_SOURCE_INTERVAL_ONLY"
    ),
    "entry_price": (
        "OPEN_OF_IMMEDIATE_NEXT_CANONICAL_SOURCE_INTERVAL"
    ),
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_execution_feasibility_authority_exists() -> None:
    assert PATH.exists()


def test_authority_binds_exact_frozen_predecessors() -> None:
    authority = _load(PATH)
    classification = _load(CLASSIFICATION_PATH)
    structural_freeze = _load(STRUCTURAL_FREEZE_PATH)

    assert (
        authority["source_remaining_execution_choice_classification_identity"]
        == classification["classification_identity"]
    )
    assert (
        authority["source_structural_execution_value_freeze_identity"]
        == structural_freeze[
            "structural_execution_value_freeze_identity"
        ]
    )


def test_exact_two_execution_feasibility_fields_are_governed() -> None:
    d = _load(PATH)

    records = d["records"]
    fields = [record["execution_field"] for record in records]

    assert len(records) == 2
    assert len(fields) == len(set(fields))
    assert set(fields) == EXPECTED_FIELDS


def test_authority_class_matches_frozen_classification() -> None:
    d = _load(PATH)
    classification = _load(CLASSIFICATION_PATH)

    expected = {
        record["execution_field"]: record["planned_authority_class"]
        for record in classification["records"]
        if record["execution_field"] in EXPECTED_FIELDS
    }

    observed = {
        record["execution_field"]: record["authority_class"]
        for record in d["records"]
    }

    assert expected == {
        field: "EXECUTION_FEASIBILITY_CONSTRAINT"
        for field in EXPECTED_FIELDS
    }
    assert observed == expected


def test_entry_timestamp_is_exactly_immediate_next_source_interval() -> None:
    d = _load(PATH)

    records = {
        record["execution_field"]: record
        for record in d["records"]
    }

    record = records["entry_timestamp"]

    assert (
        record["feasibility_rule"]
        == EXPECTED_FEASIBILITY_RULES["entry_timestamp"]
    )
    assert record["decision_timestamp_source"] == (
        "FROZEN_GENERATION3_DECISION_TIMESTAMP"
    )
    assert record["required_offset_minutes"] == 1
    assert record["later_available_bar_substitution_allowed"] is False
    assert record["synthetic_timestamp_substitution_allowed"] is False
    assert record["missing_immediate_next_interval_behavior"] == (
        "EXCLUDE_EVENT_WITH_EXPLICIT_REASON"
    )


def test_entry_price_is_open_of_exact_entry_interval() -> None:
    d = _load(PATH)

    records = {
        record["execution_field"]: record
        for record in d["records"]
    }

    record = records["entry_price"]

    assert (
        record["feasibility_rule"]
        == EXPECTED_FEASIBILITY_RULES["entry_price"]
    )
    assert record["price_field"] == "open"
    assert record["price_source"] == (
        "EXACT_CANONICAL_BAR_AT_FROZEN_ENTRY_TIMESTAMP"
    )
    assert record["condition_bar_close_allowed"] is False
    assert record["later_bar_open_substitution_allowed"] is False
    assert record["synthetic_price_substitution_allowed"] is False
    assert record["missing_entry_price_behavior"] == (
        "EXCLUDE_EVENT_WITH_EXPLICIT_REASON"
    )


def test_missing_next_interval_does_not_slide_forward() -> None:
    d = _load(PATH)

    assert d["missing_next_interval_semantics"] == (
        "EXACT_T_PLUS_ONE_MINUTE_OR_EXCLUDE"
    )
    assert d["skip_forward_to_next_available_bar"] is False
    assert d["forward_fill_allowed"] is False
    assert d["backfill_allowed"] is False
    assert d["price_imputation_allowed"] is False


def test_feasibility_authority_is_not_prior_generation_inheritance() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False
    assert d["prior_generation_execution_inheritance"] == "PROHIBITED"

    for record in d["records"]:
        assert record["uses_prior_generation_execution_as_authority"] is False
        assert record["uses_implementation_default_as_authority"] is False


def test_authority_is_result_free() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["generation1_strategy_outcomes_used"] is False
    assert d["parameter_search_used"] is False
    assert d["alternative_entry_delay_comparison_used"] is False
    assert d["alternative_entry_price_comparison_used"] is False


def test_authority_does_not_yet_authorize_generation3_execution() -> None:
    d = _load(PATH)

    assert d["authority_status"] == "FROZEN"
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["direction_dependent_execution_authorized"] is False


def test_remaining_execution_fields_stay_unresolved() -> None:
    d = _load(PATH)

    assert d["execution_feasibility_field_count"] == 2
    assert d["remaining_unresolved_execution_field_count"] == 7
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


def test_historical_evaluation_remains_unauthorized() -> None:
    d = _load(PATH)

    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
