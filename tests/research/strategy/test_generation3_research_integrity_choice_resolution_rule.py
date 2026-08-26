import json
from pathlib import Path

ROOT = Path("docs/strategy-research/generation-3")
PATH = ROOT / "24-generation-3-research-integrity-choice-resolution-rule.json"

TRACKS = (
    "sha256:4ebcb7c9d42dc3df98fe21afbd43b73e02a5f27e9a8df27974239167d032ad51"
)
INTEGRITY_AUTHORITY = (
    "sha256:af6b50da0ecfd86a38905c53a8dbcc174edd258a60c8661c84407086d234438b"
)
SAME_BAR_FREEZE = (
    "sha256:5fa68a8b4532f007354f724780fd67764be727500df0aec8d81748b4f6d430e8"
)

FIELDS = {
    "overlap_policy",
    "repeated_signal_policy",
    "simultaneous_event_ownership",
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_resolution_rule_exists() -> None:
    assert PATH.exists()


def test_rule_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)

    assert d["source_resolution_tracks_identity"] == TRACKS
    assert (
        d["source_research_integrity_execution_authority_identity"]
        == INTEGRITY_AUTHORITY
    )
    assert d["source_same_bar_structural_value_freeze_identity"] == SAME_BAR_FREEZE


def test_exact_three_research_integrity_choices_are_governed_once() -> None:
    d = _load(PATH)

    assert len(d["records"]) == 3
    assert {r["execution_field"] for r in d["records"]} == FIELDS
    assert len({r["execution_field"] for r in d["records"]}) == 3


def test_each_field_has_research_integrity_resolution_track() -> None:
    d = _load(PATH)

    for r in d["records"]:
        assert (
            r["resolution_track"]
            == "RESEARCH_INTEGRITY_VALUE_RESOLUTION"
        )
        assert r["authority_class"] == "RESEARCH_INTEGRITY_CONSTRAINT"


def test_rules_are_deterministic_and_result_free() -> None:
    d = _load(PATH)

    for r in d["records"]:
        assert r["deterministic_resolution_rule"]
        assert r["historical_outcome_evidence_used"] is False
        assert r["generation1_strategy_outcomes_used"] is False
        assert r["parameter_search_used"] is False
        assert r["implementation_defaults_used_as_authority"] is False


def test_rule_does_not_select_execution_values() -> None:
    d = _load(PATH)

    assert d["execution_values_selected"] is False
    assert d["execution_values_frozen_by_this_rule"] == 0

    for r in d["records"]:
        assert r["execution_value"] is None
        assert r["resolution_status"] == "UNRESOLVED"


def test_overlap_rule_prevents_cross_candidate_discretion() -> None:
    d = _load(PATH)
    r = next(r for r in d["records"] if r["execution_field"] == "overlap_policy")

    assert r["candidate_specific_profitability_selection_allowed"] is False
    assert r["post_event_overlap_selection_allowed"] is False
    assert r["overlap_netting_or_discounting_allowed"] is False


def test_repeated_signal_rule_prevents_post_event_discretion() -> None:
    d = _load(PATH)
    r = next(
        r
        for r in d["records"]
        if r["execution_field"] == "repeated_signal_policy"
    )

    assert r["profitability_based_signal_retention_allowed"] is False
    assert r["post_event_signal_selection_allowed"] is False
    assert r["event_reordering_allowed"] is False


def test_simultaneous_event_rule_requires_order_invariance() -> None:
    d = _load(PATH)
    r = next(
        r
        for r in d["records"]
        if r["execution_field"] == "simultaneous_event_ownership"
    )

    assert r["same_timestamp_input_permutation_may_change_result"] is False
    assert r["profitability_priority_allowed"] is False
    assert r["post_event_ownership_selection_allowed"] is False


def test_direction_dependent_execution_remains_separate() -> None:
    d = _load(PATH)

    assert d["direction_dependent_execution_authorized"] is False
    assert (
        d["direction_dependent_execution_resolution"]
        == "REQUIRES_RESOLVED_DIRECTION_FIRST"
    )


def test_remaining_execution_fields_stay_fail_closed() -> None:
    d = _load(PATH)

    assert d["currently_frozen_direction_independent_value_count"] == 6
    assert d["remaining_unresolved_execution_field_count"] == 6
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


def test_execution_and_evaluation_remain_unauthorized() -> None:
    d = _load(PATH)

    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
