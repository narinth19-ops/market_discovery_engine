import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "22-generation-3-remaining-execution-resolution-tracks.json"
)

PARTIAL_FREEZE_PATH = Path(
    "docs/strategy-research/generation-3/"
    "18-generation-3-structural-execution-value-freeze.json"
)

CLASSIFICATION_PATH = Path(
    "docs/strategy-research/generation-3/"
    "19-generation-3-remaining-execution-choice-classification.json"
)

FEASIBILITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "20-generation-3-execution-feasibility-authority.json"
)

INTEGRITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "21-generation-3-research-integrity-execution-authority.json"
)

EXPECTED_FIELDS = {
    "overlap_policy",
    "repeated_signal_policy",
    "same_bar_barrier_ordering",
    "simultaneous_event_ownership",
    "position_sizing_magnitude",
    "timeout_maximum_holding_horizon",
    "cost_accounting",
}

EXPECTED_TRACKS = {
    "RESEARCH_INTEGRITY_VALUE_RESOLUTION",
    "EXPLICIT_G3_PREREGISTRATION_VALUE_RESOLUTION",
    "EXTERNAL_MICROSTRUCTURE_VALUE_RESOLUTION",
    "STRUCTURAL_VALUE_RESOLUTION",
}

def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_resolution_tracks_artifact_exists() -> None:
    assert PATH.exists()


def test_tracks_bind_exact_frozen_predecessors() -> None:
    d = _load(PATH)
    partial = _load(PARTIAL_FREEZE_PATH)
    classification = _load(CLASSIFICATION_PATH)
    feasibility = _load(FEASIBILITY_PATH)
    integrity = _load(INTEGRITY_PATH)

    assert (
        d["source_structural_execution_value_freeze_identity"]
        == partial["structural_execution_value_freeze_identity"]
    )
    assert (
        d["source_remaining_execution_choice_classification_identity"]
        == classification["classification_identity"]
    )
    assert (
        d["source_execution_feasibility_authority_identity"]
        == feasibility["execution_feasibility_authority_identity"]
    )
    assert (
        d["source_research_integrity_execution_authority_identity"]
        == integrity["research_integrity_execution_authority_identity"]
    )


def test_exact_seven_remaining_fields_are_classified_once() -> None:
    d = _load(PATH)
    records = d["records"]
    fields = [r["execution_field"] for r in records]

    assert len(records) == 7
    assert len(fields) == len(set(fields))
    assert set(fields) == EXPECTED_FIELDS


def test_exact_resolution_tracks_are_present() -> None:
    d = _load(PATH)

    assert set(d["resolution_tracks"]) == EXPECTED_TRACKS


def test_research_integrity_choices_are_isolated() -> None:
    d = _load(PATH)
    by_field = {r["execution_field"]: r for r in d["records"]}

    for field in (
        "overlap_policy",
        "repeated_signal_policy",
        "simultaneous_event_ownership",
    ):
        assert (
            by_field[field]["resolution_track"]
            == "RESEARCH_INTEGRITY_VALUE_RESOLUTION"
        )


def test_same_bar_ordering_is_structural_value_resolution_only() -> None:
    d = _load(PATH)
    by_field = {r["execution_field"]: r for r in d["records"]}

    record = by_field["same_bar_barrier_ordering"]

    assert record["resolution_track"] == "STRUCTURAL_VALUE_RESOLUTION"
    assert record["structural_authority_established"] is True
    assert record["execution_value"] is None
    assert record["resolution_status"] == "UNRESOLVED"


def test_explicit_g3_choices_are_isolated() -> None:
    d = _load(PATH)
    by_field = {r["execution_field"]: r for r in d["records"]}

    for field in (
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
    ):
        assert (
            by_field[field]["resolution_track"]
            == "EXPLICIT_G3_PREREGISTRATION_VALUE_RESOLUTION"
        )


def test_external_microstructure_field_is_isolated() -> None:
    d = _load(PATH)
    by_field = {r["execution_field"]: r for r in d["records"]}

    record = by_field["cost_accounting"]

    assert (
        record["resolution_track"]
        == "EXTERNAL_MICROSTRUCTURE_VALUE_RESOLUTION"
    )
    assert record["external_source_required"] is True


def test_no_execution_value_is_selected_by_track_classification() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["execution_value"] is None
        assert record["resolution_status"] == "UNRESOLVED"
        assert record["value_freeze_authorized"] is False


def test_direction_dependent_execution_remains_outside_this_artifact() -> None:
    d = _load(PATH)

    assert d["direction_dependent_execution_authorized"] is False
    assert (
        d["direction_dependent_execution_resolution"]
        == "REQUIRES_RESOLVED_DIRECTION_FIRST"
    )


def test_no_contaminating_authority_is_used() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False
    assert d["historical_outcome_evidence_used"] is False
    assert d["parameter_search_used"] is False


def test_execution_and_historical_evaluation_remain_fail_closed() -> None:
    d = _load(PATH)

    assert d["remaining_unresolved_execution_field_count"] == 7
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
