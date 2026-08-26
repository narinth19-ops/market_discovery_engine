import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "14-generation-3-execution-authority-resolution-specification.json"
)

PLAN_PATH = Path(
    "docs/strategy-research/generation-3/"
    "13-generation-3-execution-field-resolution-plan.json"
)

EXPECTED_AUTHORITY_CLASSES = {
    "DATA_AVAILABILITY_CONSTRAINT",
    "EXECUTION_FEASIBILITY_CONSTRAINT",
    "EXPLICIT_NEW_G3_PREREGISTRATION_CHOICE",
    "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY",
    "MECHANISTIC_MARKET_SEMANTICS",
    "RESEARCH_INTEGRITY_CONSTRAINT",
}

REQUIRED_GLOBAL_PROHIBITIONS = {
    "HISTORICAL_OUTCOME_COMPARISON",
    "PNL_BASED_SELECTION",
    "PARAMETER_SEARCH",
    "GENERATION_1_EXECUTION_INHERITANCE",
    "GENERATION_2_EXECUTION_INHERITANCE",
    "IMPLEMENTATION_DEFAULT_PROMOTION",
    "MULTIPLE_COMPETING_VALUES",
    "POST_EVALUATION_VALUE_CHANGE",
}

def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())

def test_resolution_specification_exists() -> None:
    assert PATH.exists()

def test_specification_binds_exact_resolution_plan() -> None:
    d = _load(PATH)
    plan = _load(PLAN_PATH)

    assert (
        d["source_resolution_plan_identity"]
        == plan["resolution_plan_identity"]
    )

def test_exact_planned_authority_classes_are_specified() -> None:
    d = _load(PATH)

    observed = {
        record["authority_class"]
        for record in d["authority_class_records"]
    }

    assert observed == EXPECTED_AUTHORITY_CLASSES
    assert len(d["authority_class_records"]) == 6

def test_each_authority_class_has_one_deterministic_resolution_rule() -> None:
    d = _load(PATH)

    for record in d["authority_class_records"]:
        assert record["resolution_rule_status"] == "FROZEN"
        assert isinstance(record["resolution_rule"], str)
        assert record["resolution_rule"]
        assert record["single_value_required"] is True
        assert record["outcome_evidence_permitted"] is False
        assert record["parameter_search_permitted"] is False

def test_explicit_g3_choice_must_be_preregistered_without_empirical_selection() -> None:
    d = _load(PATH)

    by_class = {
        r["authority_class"]: r
        for r in d["authority_class_records"]
    }

    record = by_class["EXPLICIT_NEW_G3_PREREGISTRATION_CHOICE"]

    assert record["pre_evaluation_freeze_required"] is True
    assert record["scientific_rationale_required"] is True
    assert record["alternative_performance_comparison_permitted"] is False

def test_external_microstructure_authority_requires_source_identity() -> None:
    d = _load(PATH)

    by_class = {
        r["authority_class"]: r
        for r in d["authority_class_records"]
    }

    record = by_class["EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"]

    assert record["external_source_identity_required"] is True
    assert record["external_source_must_predate_evaluation"] is True

def test_structural_classes_cannot_use_implementation_defaults_as_authority() -> None:
    d = _load(PATH)

    for record in d["authority_class_records"]:
        assert record["implementation_default_is_authority"] is False
        assert record["prior_generation_precedent_is_authority"] is False

def test_global_prohibitions_are_exact_and_fail_closed() -> None:
    d = _load(PATH)

    assert set(d["global_prohibitions"]) == REQUIRED_GLOBAL_PROHIBITIONS
    assert d["validation_mode"] == "FAIL_CLOSED"

def test_specification_assigns_no_execution_values() -> None:
    d = _load(PATH)

    assert d["execution_values_assigned"] is False
    assert d["resolved_field_count"] == 0
    assert d["unresolved_field_count"] == 12
    assert d["execution_assignment_authorized"] is False

def test_historical_evaluation_remains_unauthorized() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
