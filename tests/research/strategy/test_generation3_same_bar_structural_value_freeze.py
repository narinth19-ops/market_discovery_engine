import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "23-generation-3-same-bar-structural-value-freeze.json"
)

TRACKS_PATH = Path(
    "docs/strategy-research/generation-3/"
    "22-generation-3-remaining-execution-resolution-tracks.json"
)

INTEGRITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "21-generation-3-research-integrity-execution-authority.json"
)

PARTIAL_FREEZE_PATH = Path(
    "docs/strategy-research/generation-3/"
    "18-generation-3-structural-execution-value-freeze.json"
)


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_same_bar_structural_value_freeze_exists() -> None:
    assert PATH.exists()


def test_freeze_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)
    tracks = _load(TRACKS_PATH)
    integrity = _load(INTEGRITY_PATH)
    partial = _load(PARTIAL_FREEZE_PATH)

    assert (
        d["source_resolution_tracks_identity"]
        == tracks["resolution_tracks_identity"]
    )
    assert (
        d["source_research_integrity_execution_authority_identity"]
        == integrity["research_integrity_execution_authority_identity"]
    )
    assert (
        d["source_structural_execution_value_freeze_identity"]
        == partial["structural_execution_value_freeze_identity"]
    )


def test_exact_same_bar_field_is_governed() -> None:
    d = _load(PATH)

    assert d["execution_field"] == "same_bar_barrier_ordering"
    assert d["resolution_track"] == "STRUCTURAL_VALUE_RESOLUTION"
    assert d["authority_class"] == "RESEARCH_INTEGRITY_CONSTRAINT"


def test_same_bar_value_is_direction_neutral_and_fail_closed() -> None:
    d = _load(PATH)

    assert (
        d["execution_value"]
        == "AMBIGUOUS_SAME_BAR_BARRIER_TOUCH_FAIL_CLOSED"
    )
    assert d["economic_direction_required"] is False
    assert d["direction_specific_ordering_assigned"] is False


def test_same_bar_rule_does_not_choose_stop_loss_first() -> None:
    d = _load(PATH)

    assert d["stop_loss_first_assumed"] is False
    assert d["take_profit_first_assumed"] is False
    assert d["intrabar_path_imputed"] is False
    assert d["prior_generation_collision_rule_inherited"] is False


def test_same_bar_ambiguity_does_not_create_synthetic_outcome() -> None:
    d = _load(PATH)

    assert d["synthetic_barrier_ordering_created"] is False
    assert d["ambiguous_same_bar_event_treatment"] == "EXCLUDE_EXPLICITLY"
    assert d["exclusion_reason"] == "AMBIGUOUS_SAME_BAR_BARRIER_ORDERING"


def test_resolution_is_result_free() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["generation1_strategy_outcomes_used"] is False
    assert d["parameter_search_used"] is False
    assert d["implementation_defaults_used_as_authority"] is False


def test_exactly_one_additional_execution_value_is_frozen() -> None:
    d = _load(PATH)

    assert d["execution_values_frozen_before_this_artifact"] == 5
    assert d["execution_values_frozen_by_this_artifact"] == 1
    assert d["total_direction_independent_execution_values_frozen"] == 6
    assert d["remaining_unresolved_execution_field_count"] == 6


def test_partial_freeze_does_not_authorize_execution() -> None:
    d = _load(PATH)

    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False


def test_direction_dependent_execution_remains_blocked() -> None:
    d = _load(PATH)

    assert d["direction_dependent_execution_authorized"] is False
    assert (
        d["direction_dependent_execution_resolution"]
        == "REQUIRES_RESOLVED_DIRECTION_FIRST"
    )


def test_historical_evaluation_remains_unauthorized() -> None:
    d = _load(PATH)

    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
