import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "18-generation-3-structural-execution-value-freeze.json"
)

RULE_PATH = Path(
    "docs/strategy-research/generation-3/"
    "17-generation-3-structural-execution-value-resolution-rule.json"
)

AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "16-generation-3-structural-execution-authority.json"
)

READINESS_PATH = Path(
    "docs/strategy-research/generation-3/"
    "15-generation-3-execution-value-freeze-readiness.json"
)


EXPECTED_FROZEN_FIELDS = {
    "decision_timestamp",
    "deterministic_timestamp_ordering",
    "missing_price_failure_behavior",
}

EXPECTED_STILL_UNRESOLVED_FIELDS = {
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


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_structural_execution_value_freeze_exists() -> None:
    assert PATH.exists()


def test_freeze_binds_exact_frozen_predecessors() -> None:
    freeze = _load(PATH)
    rule = _load(RULE_PATH)
    authority = _load(AUTHORITY_PATH)
    readiness = _load(READINESS_PATH)

    assert (
        freeze["source_resolution_rule_identity"]
        == rule["resolution_rule_identity"]
    )
    assert (
        freeze["source_structural_authority_identity"]
        == authority["structural_authority_identity"]
    )
    assert (
        freeze["source_value_freeze_readiness_identity"]
        == readiness["readiness_identity"]
    )


def test_exact_three_structural_execution_values_are_frozen() -> None:
    d = _load(PATH)

    records = d["frozen_records"]

    assert len(records) == 3
    assert {
        record["execution_field"]
        for record in records
    } == EXPECTED_FROZEN_FIELDS

    assert d["frozen_execution_value_count"] == 3


def test_decision_timestamp_value_is_mechanistically_frozen() -> None:
    d = _load(PATH)

    by_field = {
        record["execution_field"]: record
        for record in d["frozen_records"]
    }

    record = by_field["decision_timestamp"]

    assert (
        record["execution_value"]
        == "COMPLETED_CANONICAL_CONDITION_BAR_TIMESTAMP"
    )
    assert record["resolution_basis"] == "OBSERVABILITY_BOUNDARY"
    assert record["value_status"] == "FROZEN"


def test_timestamp_ordering_value_is_canonically_frozen() -> None:
    d = _load(PATH)

    by_field = {
        record["execution_field"]: record
        for record in d["frozen_records"]
    }

    record = by_field["deterministic_timestamp_ordering"]

    assert (
        record["execution_value"]
        == "STRICT_ASCENDING_CANONICAL_SOURCE_TIMESTAMP"
    )
    assert record["resolution_basis"] == "CANONICAL_CHRONOLOGY"
    assert record["value_status"] == "FROZEN"


def test_missing_price_behavior_is_fail_closed() -> None:
    d = _load(PATH)

    by_field = {
        record["execution_field"]: record
        for record in d["frozen_records"]
    }

    record = by_field["missing_price_failure_behavior"]

    assert (
        record["execution_value"]
        == "EXCLUDE_EVENT_WITH_EXPLICIT_REASON_NO_SUBSTITUTION"
    )
    assert (
        record["resolution_basis"]
        == "FAIL_CLOSED_DATA_INTEGRITY"
    )
    assert record["value_status"] == "FROZEN"


def test_exact_nine_execution_fields_remain_unresolved() -> None:
    d = _load(PATH)

    records = d["unresolved_records"]

    assert len(records) == 9

    assert {
        record["execution_field"]
        for record in records
    } == EXPECTED_STILL_UNRESOLVED_FIELDS

    assert d["unresolved_execution_field_count"] == 9

    for record in records:
        assert record["execution_value"] is None
        assert record["value_status"] == "UNRESOLVED"
        assert record["execution_authorized"] is False


def test_structural_freeze_does_not_promote_prior_generation_semantics() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False
    assert d["historical_outcome_evidence_used"] is False
    assert d["generation1_strategy_outcomes_used"] is False
    assert d["parameter_search_used"] is False


def test_partial_value_freeze_does_not_authorize_execution() -> None:
    d = _load(PATH)

    assert d["all_execution_values_frozen"] is False
    assert d["execution_assignment_complete"] is False
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"] == "FAIL_CLOSED"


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
    assert (
        d["generation3_historical_evaluation"]
        == "NOT_AUTHORIZED"
    )
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
