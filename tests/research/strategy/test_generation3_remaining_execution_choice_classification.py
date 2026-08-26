import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "19-generation-3-remaining-execution-choice-classification.json"
)

FREEZE_PATH = Path(
    "docs/strategy-research/generation-3/"
    "18-generation-3-structural-execution-value-freeze.json"
)

PLAN_PATH = Path(
    "docs/strategy-research/generation-3/"
    "13-generation-3-execution-field-resolution-plan.json"
)


EXPECTED_REMAINING_FIELDS = {
    "entry_timestamp",
    "entry_price",
    "same_bar_barrier_ordering",
    "repeated_signal_policy",
    "overlap_policy",
    "simultaneous_event_ownership",
    "position_sizing_magnitude",
    "timeout_maximum_holding_horizon",
    "cost_accounting",
}

EXPECTED_AUTHORITY_CLASSES = {
    "EXECUTION_FEASIBILITY_CONSTRAINT",
    "RESEARCH_INTEGRITY_CONSTRAINT",
    "EXPLICIT_NEW_G3_PREREGISTRATION_CHOICE",
    "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY",
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_remaining_execution_choice_classification_exists() -> None:
    assert PATH.exists()


def test_classification_binds_exact_partial_value_freeze() -> None:
    d = _load(PATH)
    freeze = _load(FREEZE_PATH)

    assert (
        d["source_structural_execution_value_freeze_identity"]
        == freeze["structural_execution_value_freeze_identity"]
    )


def test_classification_binds_exact_resolution_plan() -> None:
    d = _load(PATH)
    plan = _load(PLAN_PATH)

    assert (
        d["source_resolution_plan_identity"]
        == plan["resolution_plan_identity"]
    )


def test_exact_nine_remaining_fields_are_classified_once() -> None:
    d = _load(PATH)

    fields = [
        record["execution_field"]
        for record in d["records"]
    ]

    assert len(fields) == 9
    assert len(fields) == len(set(fields))
    assert set(fields) == EXPECTED_REMAINING_FIELDS


def test_exact_four_remaining_authority_classes_are_present() -> None:
    d = _load(PATH)

    observed = {
        record["planned_authority_class"]
        for record in d["records"]
    }

    assert observed == EXPECTED_AUTHORITY_CLASSES


def test_authority_class_matches_frozen_resolution_plan() -> None:
    d = _load(PATH)
    plan = _load(PLAN_PATH)

    expected = {
        record["execution_field"]:
            record["planned_authority_class"]
        for record in plan["records"]
        if record["execution_field"] in EXPECTED_REMAINING_FIELDS
    }

    observed = {
        record["execution_field"]:
            record["planned_authority_class"]
        for record in d["records"]
    }

    assert observed == expected


def test_no_execution_value_is_selected_by_classification() -> None:
    d = _load(PATH)

    assert d["execution_values_assigned"] is False
    assert d["resolved_field_count"] == 0
    assert d["unresolved_field_count"] == 9

    for record in d["records"]:
        assert record["execution_value"] is None
        assert record["resolution_status"] == "UNRESOLVED"


def test_explicit_g3_choices_are_isolated() -> None:
    d = _load(PATH)

    fields = {
        record["execution_field"]
        for record in d["records"]
        if (
            record["planned_authority_class"]
            == "EXPLICIT_NEW_G3_PREREGISTRATION_CHOICE"
        )
    }

    assert fields == {
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
    }


def test_external_authority_field_is_isolated() -> None:
    d = _load(PATH)

    fields = {
        record["execution_field"]
        for record in d["records"]
        if (
            record["planned_authority_class"]
            == "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"
        )
    }

    assert fields == {"cost_accounting"}


def test_execution_feasibility_fields_are_isolated() -> None:
    d = _load(PATH)

    fields = {
        record["execution_field"]
        for record in d["records"]
        if (
            record["planned_authority_class"]
            == "EXECUTION_FEASIBILITY_CONSTRAINT"
        )
    }

    assert fields == {
        "entry_timestamp",
        "entry_price",
    }


def test_research_integrity_fields_are_isolated() -> None:
    d = _load(PATH)

    fields = {
        record["execution_field"]
        for record in d["records"]
        if (
            record["planned_authority_class"]
            == "RESEARCH_INTEGRITY_CONSTRAINT"
        )
    }

    assert fields == {
        "same_bar_barrier_ordering",
        "repeated_signal_policy",
        "overlap_policy",
        "simultaneous_event_ownership",
    }


def test_no_prior_generation_or_implementation_default_is_authority() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False
    assert d["historical_outcome_evidence_used"] is False
    assert d["parameter_search_used"] is False


def test_execution_and_evaluation_remain_fail_closed() -> None:
    d = _load(PATH)

    assert d["validation_mode"] == "FAIL_CLOSED"
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["direction_dependent_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
