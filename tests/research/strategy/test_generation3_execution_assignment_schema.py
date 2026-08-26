import json
from pathlib import Path

SCHEMA_PATH = Path(
    "docs/strategy-research/generation-3/"
    "08-generation-3-execution-assignment-schema.json"
)
REGISTRY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "04-generation-3-hypothesis-registry.json"
)
DIRECTION_PATH = Path(
    "docs/strategy-research/generation-3/"
    "06-generation-3-direction-adjudication.json"
)
AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "07-generation-3-execution-semantics-authority-contract.md"
)

EXPECTED_CANDIDATE_IDS = {
    f"G3_DESIGN_{index:02d}_V1" for index in range(1, 12)
}

DIRECTION_INDEPENDENT_ELIGIBLE_FIELDS = {
    "decision_timestamp",
    "entry_timestamp",
    "entry_price",
    "timeout_maximum_holding_horizon",
    "same_bar_barrier_ordering",
    "repeated_signal_policy",
    "overlap_policy",
    "position_sizing_magnitude",
    "cost_accounting",
    "missing_price_failure_behavior",
    "simultaneous_event_ownership",
    "deterministic_timestamp_ordering",
}

DIRECTION_DEPENDENT_BLOCKED_FIELDS = {
    "position_direction",
    "take_profit_semantics",
    "stop_loss_semantics",
    "signed_position_sizing",
    "signed_pnl_accounting",
    "direction_specific_gap_handling",
}

REQUIRED_FAIL_CLOSED_RULES = {
    "UNKNOWN_CANDIDATE_ID",
    "MISSING_CANDIDATE",
    "DUPLICATE_CANDIDATE",
    "LINEAGE_IDENTITY_MISMATCH",
    "UNRESOLVED_DIRECTION_WITH_DIRECTION_DEPENDENT_ASSIGNMENT",
    "IMPLICIT_GENERATION_1_INHERITANCE",
    "IMPLEMENTATION_DEFAULT_SUBSTITUTION",
    "MULTIPLE_EXECUTION_ALTERNATIVES",
    "OUTCOME_INFORMED_ASSIGNMENT",
    "MISSING_REQUIRED_EXECUTION_FIELD",
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_execution_assignment_schema_exists() -> None:
    assert SCHEMA_PATH.exists()


def test_schema_is_result_free_and_does_not_authorize_execution() -> None:
    schema = _load(SCHEMA_PATH)

    assert schema["schema_status"] == "FROZEN"
    assert schema["assignment_status"] == "UNRESOLVED"
    assert schema["historical_evaluation_authorized"] is False
    assert schema["optimization_authorized"] is False
    assert schema["historical_outcome_evidence_used"] is False
    assert schema["generation1_strategy_outcomes_used"] is False


def test_schema_binds_exact_frozen_lineage_identities() -> None:
    schema = _load(SCHEMA_PATH)
    registry = _load(REGISTRY_PATH)
    direction = _load(DIRECTION_PATH)

    assert schema["source_registry_identity"] == registry["registry_identity"]
    assert (
        schema["source_direction_adjudication_identity"]
        == direction["adjudication_identity"]
    )
    assert schema["source_execution_authority_path"] == str(AUTHORITY_PATH)


def test_direction_independent_fields_are_explicit_and_exact() -> None:
    schema = _load(SCHEMA_PATH)

    assert (
        set(schema["direction_independent_fields_eligible_for_result_free_freeze"])
        == DIRECTION_INDEPENDENT_ELIGIBLE_FIELDS
    )


def test_direction_dependent_fields_wait_for_resolved_direction() -> None:
    schema = _load(SCHEMA_PATH)

    assert (
        set(schema["direction_dependent_fields_blocked_until_direction_resolved"])
        == DIRECTION_DEPENDENT_BLOCKED_FIELDS
    )
    assert (
        DIRECTION_INDEPENDENT_ELIGIBLE_FIELDS
        & DIRECTION_DEPENDENT_BLOCKED_FIELDS
        == set()
    )


def test_schema_covers_the_exact_frozen_11_candidate_family() -> None:
    schema = _load(SCHEMA_PATH)
    records = schema["records"]
    candidate_ids = [record["generation3_candidate_id"] for record in records]

    assert len(records) == 11
    assert len(candidate_ids) == len(set(candidate_ids))
    assert set(candidate_ids) == EXPECTED_CANDIDATE_IDS


def test_all_candidates_remain_unresolved_and_fail_closed() -> None:
    schema = _load(SCHEMA_PATH)

    for record in schema["records"]:
        assert record["economic_direction"] == "UNRESOLVED"
        assert record["execution_assignment_status"] == "UNRESOLVED"
        assert record["direction_dependent_assignment_authorized"] is False
        assert record["historical_evaluation_authorized"] is False


def test_candidate_lineage_matches_registry_and_direction_adjudication() -> None:
    schema = _load(SCHEMA_PATH)
    registry = _load(REGISTRY_PATH)
    direction = _load(DIRECTION_PATH)

    schema_by_id = {
        record["generation3_candidate_id"]: record
        for record in schema["records"]
    }
    registry_by_id = {
        record["generation3_candidate_id"]: record
        for record in registry["records"]
    }
    direction_by_id = {
        record["generation3_candidate_id"]: record
        for record in direction["records"]
    }

    assert set(schema_by_id) == set(registry_by_id) == set(direction_by_id)

    for candidate_id, record in schema_by_id.items():
        assert record["canonical_cluster_id"] == (
            registry_by_id[candidate_id]["canonical_cluster_id"]
        )
        assert record["canonical_pattern"] == (
            registry_by_id[candidate_id]["canonical_pattern"]
        )
        assert record["economic_direction"] == (
            direction_by_id[candidate_id]["economic_direction"]
        )


def test_validation_rules_are_explicit_and_fail_closed() -> None:
    schema = _load(SCHEMA_PATH)

    assert schema["validation_mode"] == "FAIL_CLOSED"
    assert set(schema["fail_closed_rules"]) == REQUIRED_FAIL_CLOSED_RULES


def test_generation3_historical_evaluation_remains_unauthorized() -> None:
    schema = _load(SCHEMA_PATH)

    assert schema["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert schema["generation3_optimization"] == "NOT_AUTHORIZED"
