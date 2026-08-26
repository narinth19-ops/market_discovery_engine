import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "25-generation-3-research-integrity-execution-value-freeze.json"
)

RULE_PATH = Path(
    "docs/strategy-research/generation-3/"
    "24-generation-3-research-integrity-choice-resolution-rule.json"
)

TRACKS_PATH = Path(
    "docs/strategy-research/generation-3/"
    "22-generation-3-remaining-execution-resolution-tracks.json"
)

SAME_BAR_PATH = Path(
    "docs/strategy-research/generation-3/"
    "23-generation-3-same-bar-structural-value-freeze.json"
)

EXPECTED_FIELDS = {
    "overlap_policy",
    "repeated_signal_policy",
    "simultaneous_event_ownership",
}

EXPECTED_RULE_IDENTITY = (
    "sha256:"
    "ed2359fe67ca7e9075880bf8ce6b9b91"
    "dbe4a252e2215ce8042c860642eb0eda"
)

EXPECTED_TRACKS_IDENTITY = (
    "sha256:"
    "4ebcb7c9d42dc3df98fe21afbd43b73"
    "e02a5f27e9a8df27974239167d032ad51"
)

EXPECTED_SAME_BAR_IDENTITY = (
    "sha256:"
    "5fa68a8b4532f007354f724780fd6776"
    "4be727500df0aec8d81748b4f6d430e8"
)


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    data = json.loads(path.read_text())
    assert isinstance(data, dict)
    return data


def test_research_integrity_execution_value_freeze_exists() -> None:
    assert PATH.exists()


def test_freeze_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)

    assert d["source_resolution_rule_identity"] == EXPECTED_RULE_IDENTITY
    assert d["source_resolution_tracks_identity"] == EXPECTED_TRACKS_IDENTITY
    assert (
        d["source_same_bar_structural_value_freeze_identity"]
        == EXPECTED_SAME_BAR_IDENTITY
    )


def test_exact_three_research_integrity_fields_are_frozen_once() -> None:
    d = _load(PATH)

    records = d["records"]

    assert len(records) == 3
    assert {r["execution_field"] for r in records} == EXPECTED_FIELDS
    assert len({r["execution_field"] for r in records}) == 3

    for record in records:
        assert record["resolution_track"] == (
            "RESEARCH_INTEGRITY_VALUE_RESOLUTION"
        )
        assert record["resolution_status"] == "FROZEN"
        assert isinstance(record["execution_value"], str)
        assert record["execution_value"]


def test_overlap_policy_is_candidate_neutral_and_non_discretionary() -> None:
    d = _load(PATH)

    record = next(
        r for r in d["records"]
        if r["execution_field"] == "overlap_policy"
    )

    assert record["candidate_specific"] is False
    assert record["outcome_dependent"] is False
    assert record["profitability_priority_allowed"] is False
    assert record["post_event_discretion_allowed"] is False
    assert record["historical_outcomes_used"] is False
    assert record["parameter_search_used"] is False


def test_repeated_signal_policy_is_deterministic_and_result_free() -> None:
    d = _load(PATH)

    record = next(
        r for r in d["records"]
        if r["execution_field"] == "repeated_signal_policy"
    )

    assert record["candidate_specific"] is False
    assert record["outcome_dependent"] is False
    assert record["post_event_discretion_allowed"] is False
    assert record["historical_outcomes_used"] is False
    assert record["parameter_search_used"] is False
    assert record["deterministic"] is True


def test_simultaneous_event_ownership_is_input_order_invariant() -> None:
    d = _load(PATH)

    record = next(
        r for r in d["records"]
        if r["execution_field"] == "simultaneous_event_ownership"
    )

    assert record["candidate_specific"] is False
    assert record["outcome_dependent"] is False
    assert record["input_order_invariant"] is True
    assert record["profitability_priority_allowed"] is False
    assert record["post_event_discretion_allowed"] is False
    assert record["historical_outcomes_used"] is False


def test_no_generation1_or_implementation_authority_is_promoted() -> None:
    d = _load(PATH)

    assert (
        d["generation1_execution_precedent_used_as_authority"]
        is False
    )
    assert d["implementation_defaults_used_as_authority"] is False
    assert d["historical_outcome_evidence_used"] is False
    assert d["parameter_search_used"] is False


def test_exactly_three_additional_execution_values_are_frozen() -> None:
    d = _load(PATH)

    assert d["execution_values_frozen_by_this_artifact"] == 3
    assert d["previously_frozen_direction_independent_value_count"] == 6
    assert d["currently_frozen_direction_independent_value_count"] == 9
    assert d["remaining_unresolved_execution_field_count"] == 3


def test_remaining_unresolved_fields_stay_fail_closed() -> None:
    d = _load(PATH)

    assert set(d["remaining_unresolved_execution_fields"]) == {
        "cost_accounting",
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
    }

    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


def test_direction_dependent_execution_remains_blocked() -> None:
    d = _load(PATH)

    assert d["direction_dependent_execution_authorized"] is False
    assert (
        d["direction_dependent_execution_resolution"]
        == "REQUIRES_RESOLVED_DIRECTION_FIRST"
    )


def test_execution_and_historical_evaluation_remain_unauthorized() -> None:
    d = _load(PATH)

    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
