import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "21-generation-3-research-integrity-execution-authority.json"
)

CLASSIFICATION_PATH = Path(
    "docs/strategy-research/generation-3/"
    "19-generation-3-remaining-execution-choice-classification.json"
)

FEASIBILITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "20-generation-3-execution-feasibility-authority.json"
)

EXPECTED_FIELDS = {
    "overlap_policy",
    "repeated_signal_policy",
    "same_bar_barrier_ordering",
    "simultaneous_event_ownership",
}

STRUCTURALLY_JUSTIFIED_FIELDS = {
    "same_bar_barrier_ordering",
}

NON_UNIQUE_G3_CHOICE_FIELDS = {
    "overlap_policy",
    "repeated_signal_policy",
    "simultaneous_event_ownership",
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_research_integrity_execution_authority_exists() -> None:
    assert PATH.exists()


def test_authority_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)
    classification = _load(CLASSIFICATION_PATH)
    feasibility = _load(FEASIBILITY_PATH)

    assert (
        d["source_remaining_execution_choice_classification_identity"]
        == classification["classification_identity"]
    )
    assert (
        d["source_execution_feasibility_authority_identity"]
        == feasibility["execution_feasibility_authority_identity"]
    )


def test_exact_four_research_integrity_fields_are_adjudicated_once() -> None:
    d = _load(PATH)

    fields = [r["execution_field"] for r in d["records"]]

    assert len(fields) == 4
    assert len(fields) == len(set(fields))
    assert set(fields) == EXPECTED_FIELDS


def test_authority_class_matches_frozen_classification() -> None:
    d = _load(PATH)
    classification = _load(CLASSIFICATION_PATH)

    expected = {
        r["execution_field"]: r["planned_authority_class"]
        for r in classification["records"]
        if r["execution_field"] in EXPECTED_FIELDS
    }

    observed = {
        r["execution_field"]: r["planned_authority_class"]
        for r in d["records"]
    }

    assert observed == expected
    assert set(observed.values()) == {"RESEARCH_INTEGRITY_CONSTRAINT"}


def test_only_same_bar_ordering_has_structural_integrity_authority() -> None:
    d = _load(PATH)

    established = {
        r["execution_field"]
        for r in d["records"]
        if r["research_integrity_authority_status"]
        == "STRUCTURAL_AUTHORITY_ESTABLISHED"
    }

    assert established == STRUCTURALLY_JUSTIFIED_FIELDS
    assert d["structural_integrity_authority_field_count"] == 1


def test_three_non_unique_fields_remain_explicit_g3_choices() -> None:
    d = _load(PATH)

    unresolved = {
        r["execution_field"]
        for r in d["records"]
        if r["research_integrity_authority_status"]
        == "NON_UNIQUE_EXECUTION_CHOICE"
    }

    assert unresolved == NON_UNIQUE_G3_CHOICE_FIELDS
    assert d["non_unique_execution_choice_field_count"] == 3


def test_same_bar_authority_does_not_copy_stop_loss_first() -> None:
    d = _load(PATH)

    record = next(
        r
        for r in d["records"]
        if r["execution_field"] == "same_bar_barrier_ordering"
    )

    assert record["execution_value"] is None
    assert record["resolution_status"] == "UNRESOLVED"
    assert record["structural_rationale"] == (
        "OHLC_DATA_DOES_NOT_IDENTIFY_INTRABAR_BARRIER_ORDER"
    )
    assert record["value_requires_separate_preregistration"] is True


def test_non_unique_fields_have_no_execution_values() -> None:
    d = _load(PATH)

    for record in d["records"]:
        if record["execution_field"] in NON_UNIQUE_G3_CHOICE_FIELDS:
            assert record["execution_value"] is None
            assert record["resolution_status"] == "UNRESOLVED"
            assert record["value_requires_separate_preregistration"] is True


def test_prior_generation_and_implementation_defaults_are_reference_only() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False
    assert d["historical_outcome_evidence_used"] is False
    assert d["parameter_search_used"] is False


def test_authority_does_not_freeze_any_execution_values() -> None:
    d = _load(PATH)

    assert d["execution_values_frozen_by_this_authority"] == 0
    assert d["remaining_unresolved_execution_field_count"] == 7
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


def test_execution_and_historical_evaluation_remain_unauthorized() -> None:
    d = _load(PATH)

    assert d["validation_mode"] == "FAIL_CLOSED"
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["direction_dependent_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
