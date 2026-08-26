import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "15-generation-3-execution-value-freeze-readiness.json"
)

SPEC_PATH = Path(
    "docs/strategy-research/generation-3/"
    "14-generation-3-execution-authority-resolution-specification.json"
)

PLAN_PATH = Path(
    "docs/strategy-research/generation-3/"
    "13-generation-3-execution-field-resolution-plan.json"
)

EXPECTED_FIELDS = {
    "cost_accounting",
    "decision_timestamp",
    "deterministic_timestamp_ordering",
    "entry_price",
    "entry_timestamp",
    "missing_price_failure_behavior",
    "overlap_policy",
    "position_sizing_magnitude",
    "repeated_signal_policy",
    "same_bar_barrier_ordering",
    "simultaneous_event_ownership",
    "timeout_maximum_holding_horizon",
}

ALLOWED_READINESS_STATES = {
    "READY_FOR_RESULT_FREE_VALUE_FREEZE",
    "BLOCKED_EXTERNAL_AUTHORITY_REQUIRED",
    "BLOCKED_EXPLICIT_G3_CHOICE_REQUIRED",
    "BLOCKED_ADDITIONAL_RATIONALE_REQUIRED",
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_value_freeze_readiness_artifact_exists() -> None:
    assert PATH.exists()


def test_readiness_binds_exact_resolution_specification_and_plan() -> None:
    d = _load(PATH)
    spec = _load(SPEC_PATH)
    plan = _load(PLAN_PATH)

    assert (
        d["source_resolution_specification_identity"]
        == spec["resolution_specification_identity"]
    )
    assert (
        d["source_resolution_plan_identity"]
        == plan["resolution_plan_identity"]
    )


def test_exact_12_execution_fields_are_classified_once() -> None:
    d = _load(PATH)

    records = d["records"]
    fields = [r["execution_field"] for r in records]

    assert len(records) == 12
    assert len(fields) == len(set(fields))
    assert set(fields) == EXPECTED_FIELDS


def test_readiness_state_is_explicit_and_fail_closed() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["readiness_state"] in ALLOWED_READINESS_STATES
        assert record["execution_value"] is None
        assert record["value_frozen"] is False
        assert record["execution_authorized"] is False


def test_authority_class_matches_frozen_resolution_plan() -> None:
    d = _load(PATH)
    plan = _load(PLAN_PATH)

    expected = {
        r["execution_field"]: r["planned_authority_class"]
        for r in plan["records"]
    }

    observed = {
        r["execution_field"]: r["authority_class"]
        for r in d["records"]
    }

    assert observed == expected


def test_external_authority_field_cannot_be_ready_without_source() -> None:
    d = _load(PATH)

    records = {
        r["execution_field"]: r
        for r in d["records"]
    }

    record = records["cost_accounting"]

    assert (
        record["authority_class"]
        == "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"
    )

    if record["external_source_identity"] is None:
        assert (
            record["readiness_state"]
            == "BLOCKED_EXTERNAL_AUTHORITY_REQUIRED"
        )
        assert record["value_freeze_authorized"] is False


def test_explicit_g3_choices_cannot_be_ready_without_frozen_rationale() -> None:
    d = _load(PATH)

    for field in (
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
    ):
        record = next(
            r for r in d["records"]
            if r["execution_field"] == field
        )

        assert (
            record["authority_class"]
            == "EXPLICIT_NEW_G3_PREREGISTRATION_CHOICE"
        )

        if record["scientific_rationale_identity"] is None:
            assert (
                record["readiness_state"]
                == "BLOCKED_EXPLICIT_G3_CHOICE_REQUIRED"
            )
            assert record["value_freeze_authorized"] is False


def test_ready_fields_require_complete_result_free_authority() -> None:
    d = _load(PATH)

    for record in d["records"]:
        if (
            record["readiness_state"]
            == "READY_FOR_RESULT_FREE_VALUE_FREEZE"
        ):
            assert record["result_free_authority_complete"] is True
            assert record["value_freeze_authorized"] is True
            assert record["authority_evidence_identity"] is not None
        else:
            assert record["value_freeze_authorized"] is False


def test_readiness_artifact_does_not_assign_any_execution_values() -> None:
    d = _load(PATH)

    assert d["execution_values_assigned"] is False
    assert d["frozen_execution_value_count"] == 0
    assert d["execution_assignment_authorized"] is False


def test_historical_evaluation_and_optimization_remain_unauthorized() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["generation1_strategy_outcomes_used"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
