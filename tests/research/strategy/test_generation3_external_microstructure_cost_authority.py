import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "26-generation-3-external-microstructure-cost-authority.json"
)

SOURCE_TRACKS_IDENTITY = (
    "sha256:4ebcb7c9d42dc3df98fe21afbd43b73e02a5f27e9a8df27974239167d032ad51"
)

SOURCE_RESEARCH_INTEGRITY_FREEZE_IDENTITY = (
    "sha256:90b73d026778f47d61a24ac2a8b06533df203ce4cda14404c6f6960f7fe2b5b0"
)

REQUIRED_COST_COMPONENTS = {
    "spread",
    "commission",
    "slippage",
    "financing",
}

PROHIBITED_AUTHORITY_SOURCES = {
    "GENERATION_1_EXECUTION_PRECEDENT",
    "GENERATION_2_EXECUTION_PRECEDENT",
    "GENERATION_3_HISTORICAL_STRATEGY_OUTCOMES",
    "IMPLEMENTATION_DEFAULT",
    "PROFITABILITY_PRESERVING_COST_SELECTION",
    "EDGE_SPECIFIC_COST_TUNING",
    "POST_EVALUATION_COST_SELECTION",
}


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    with path.open() as f:
        return json.load(f)


def test_external_microstructure_cost_authority_exists() -> None:
    assert PATH.exists()


def test_authority_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)

    assert d["source_resolution_tracks_identity"] == SOURCE_TRACKS_IDENTITY
    assert (
        d["source_research_integrity_execution_value_freeze_identity"]
        == SOURCE_RESEARCH_INTEGRITY_FREEZE_IDENTITY
    )


def test_exact_cost_accounting_field_is_governed() -> None:
    d = _load(PATH)

    assert d["execution_field"] == "cost_accounting"
    assert d["authority_class"] == "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"
    assert (
        d["resolution_track"]
        == "EXTERNAL_MICROSTRUCTURE_VALUE_RESOLUTION"
    )


def test_external_source_is_mandatory_before_value_freeze() -> None:
    d = _load(PATH)

    assert d["external_source_required"] is True
    assert d["identified_external_source_available"] is False
    assert d["external_source_identity"] is None
    assert d["authority_evidence_identity"] is None
    assert d["value_freeze_authorized"] is False
    assert d["resolution_status"] == "UNRESOLVED"


def test_external_authority_must_predate_generation3_evaluation() -> None:
    d = _load(PATH)

    assert d["source_must_predate_generation3_evaluation"] is True
    assert d["source_must_be_independent_of_strategy_outcomes"] is True
    assert d["post_evaluation_source_selection_allowed"] is False


def test_exact_required_cost_components_are_declared() -> None:
    d = _load(PATH)

    assert set(d["required_cost_components"]) == REQUIRED_COST_COMPONENTS
    assert len(d["required_cost_components"]) == 4


def test_cost_authority_requires_market_and_execution_context() -> None:
    d = _load(PATH)

    requirements = d["external_authority_requirements"]

    assert requirements["instrument_identity_required"] is True
    assert requirements["venue_or_execution_context_required"] is True
    assert requirements["cost_unit_definition_required"] is True
    assert requirements["timestamp_or_effective_period_required"] is True
    assert requirements["source_provenance_required"] is True
    assert requirements["source_identity_required"] is True


def test_cost_authority_must_define_mapping_to_execution_accounting() -> None:
    d = _load(PATH)

    mapping = d["execution_mapping_requirements"]

    assert mapping["entry_cost_mapping_required"] is True
    assert mapping["exit_cost_mapping_required"] is True
    assert mapping["round_trip_semantics_required"] is True
    assert mapping["financing_applicability_rule_required"] is True
    assert mapping["missing_cost_behavior_required"] is True
    assert mapping["unit_conversion_rule_required"] is True


def test_missing_or_inapplicable_cost_component_must_be_explicit() -> None:
    d = _load(PATH)

    assert (
        d["missing_component_behavior"]
        == "EXPLICIT_NOT_APPLICABLE_OR_FAIL_CLOSED"
    )
    assert d["implicit_zero_cost_allowed"] is False
    assert d["implementation_default_zero_cost_allowed"] is False


def test_prohibited_authority_sources_are_exact() -> None:
    d = _load(PATH)

    assert set(d["prohibited_authority_sources"]) == PROHIBITED_AUTHORITY_SOURCES
    assert len(d["prohibited_authority_sources"]) == len(
        PROHIBITED_AUTHORITY_SOURCES
    )


def test_no_cost_value_is_frozen_by_this_authority() -> None:
    d = _load(PATH)

    assert d["execution_value"] is None
    assert d["execution_value_selected"] is False
    assert d["cost_value_frozen"] is False
    assert d["execution_values_frozen_by_this_authority"] == 0


def test_no_prior_generation_or_implementation_authority_is_promoted() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["generation2_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False
    assert d["historical_outcome_evidence_used"] is False
    assert d["parameter_search_used"] is False


def test_remaining_execution_state_stays_fail_closed() -> None:
    d = _load(PATH)

    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


def test_direction_dependent_execution_remains_separate() -> None:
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
