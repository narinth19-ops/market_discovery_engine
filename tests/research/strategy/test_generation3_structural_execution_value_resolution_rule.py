import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "17-generation-3-structural-execution-value-resolution-rule.json"
)

STRUCTURAL_AUTHORITY_PATH = Path(
    "docs/strategy-research/generation-3/"
    "16-generation-3-structural-execution-authority.json"
)

EXPECTED_FIELDS = {
    "decision_timestamp",
    "deterministic_timestamp_ordering",
    "missing_price_failure_behavior",
}

EXPECTED_AUTHORITY_CLASSES = {
    "decision_timestamp": "OBSERVABILITY_BOUNDARY",
    "deterministic_timestamp_ordering": "CANONICAL_CHRONOLOGY",
    "missing_price_failure_behavior": "FAIL_CLOSED_DATA_INTEGRITY",
}

REQUIRED_RULE_PROPERTIES = {
    "DETERMINISTIC",
    "RESULT_FREE",
    "NO_PARAMETER_SEARCH",
    "NO_IMPLEMENTATION_DEFAULT_INHERITANCE",
    "NO_PRIOR_GENERATION_EXECUTION_INHERITANCE",
    "FAIL_CLOSED_IF_AMBIGUOUS",
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_structural_value_resolution_rule_exists() -> None:
    assert PATH.exists()


def test_rule_binds_exact_structural_authority() -> None:
    rule = _load(PATH)
    authority = _load(STRUCTURAL_AUTHORITY_PATH)

    assert (
        rule["source_structural_authority_identity"]
        == authority["structural_authority_identity"]
    )


def test_exact_three_structurally_established_fields_are_governed() -> None:
    rule = _load(PATH)

    records = rule["records"]
    fields = [record["execution_field"] for record in records]

    assert len(records) == 3
    assert len(fields) == len(set(fields))
    assert set(fields) == EXPECTED_FIELDS


def test_authority_rationale_matches_frozen_structural_authority() -> None:
    rule = _load(PATH)

    observed = {
        record["execution_field"]: record["structural_rationale_class"]
        for record in rule["records"]
    }

    assert observed == EXPECTED_AUTHORITY_CLASSES


def test_each_field_has_exactly_one_deterministic_resolution_rule() -> None:
    rule = _load(PATH)

    for record in rule["records"]:
        assert isinstance(record["resolution_rule"], str)
        assert record["resolution_rule"].strip()
        assert record["resolution_rule_cardinality"] == 1
        assert record["multiple_resolution_rules_allowed"] is False


def test_resolution_rules_are_result_free() -> None:
    rule = _load(PATH)

    assert rule["historical_outcome_evidence_used"] is False
    assert rule["generation1_strategy_outcomes_used"] is False
    assert rule["parameter_search_used"] is False

    for record in rule["records"]:
        assert set(record["rule_properties"]) == REQUIRED_RULE_PROPERTIES


def test_rule_does_not_yet_freeze_execution_values() -> None:
    rule = _load(PATH)

    assert rule["execution_values_assigned"] is False
    assert rule["frozen_execution_value_count"] == 0
    assert rule["execution_value_freeze_authorized"] is False

    for record in rule["records"]:
        assert record["resolved_execution_value"] is None
        assert record["execution_value_frozen"] is False


def test_six_non_unique_fields_remain_outside_this_rule() -> None:
    rule = _load(PATH)

    assert rule["non_unique_execution_choice_field_count"] == 6
    assert (
        rule["non_unique_execution_choices_governed_by_this_rule"]
        is False
    )


def test_execution_and_evaluation_remain_unauthorized() -> None:
    rule = _load(PATH)

    assert rule["execution_assignment_authorized"] is False
    assert rule["historical_evaluation_authorized"] is False
    assert (
        rule["generation3_historical_evaluation"]
        == "NOT_AUTHORIZED"
    )
    assert rule["generation3_optimization"] == "NOT_AUTHORIZED"
    assert rule["validation_mode"] == "FAIL_CLOSED"
