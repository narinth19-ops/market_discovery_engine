import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "41-generation-3-external-transaction-cost-authority-acquisition-handoff.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_external_transaction_cost_authority_acquisition_handoff_exists() -> None:
    assert PATH.exists()


def test_handoff_binds_exact_m39_and_m40_predecessors() -> None:
    d = _load()

    assert (
        d[
            "source_external_transaction_cost_authority_acquisition_contract_identity"
        ]
        == "sha256:71b54ab0e0e1d48d40e32ad8c95a1fef01f68a81bc53d6c9f7533d16237038c4"
    )
    assert (
        d["source_external_transaction_cost_source_identification_identity"]
        == "sha256:846572e5abe4570a0f505dd8a816385b1483fef1ccc068c4cf955f0c5123233d"
    )


def test_handoff_governs_exact_transaction_cost_execution_field() -> None:
    d = _load()

    assert (
        d["execution_field"]
        == "cost_accounting_transaction_cost_authority"
    )
    assert d["instrument"] == "XAUUSD"


def test_repository_native_acquisition_is_closed() -> None:
    d = _load()

    assert d["repository_native_source_search_exhausted"] is True
    assert d["repository_native_authority_available"] is False
    assert d["further_repository_native_source_search_authorized"] is False


def test_external_authority_acquisition_is_now_required() -> None:
    d = _load()

    assert d["external_authority_acquisition_required"] is True
    assert (
        d["handoff_status"]
        == "EXTERNAL_AUTHORITY_ACQUISITION_REQUIRED"
    )
    assert (
        d["progress_condition"]
        == "ADMISSIBLE_EXTERNAL_TRANSACTION_COST_AUTHORITY_REQUIRED"
    )


def test_exact_cost_components_remain_required() -> None:
    d = _load()

    assert d["required_cost_components"] == [
        "spread",
        "commission",
        "slippage",
        "financing",
    ]


def test_external_evidence_requirements_are_exact() -> None:
    d = _load()

    assert d["instrument_identity_required"] is True
    assert d["venue_or_execution_context_required"] is True
    assert d["source_identity_required"] is True
    assert d["source_provenance_required"] is True
    assert d["timestamp_or_effective_period_required"] is True
    assert d["cost_unit_definition_required"] is True
    assert d["execution_accounting_mapping_required"] is True
    assert d["immutable_evidence_identity_required"] is True


def test_external_source_hierarchy_remains_frozen() -> None:
    d = _load()

    assert d["source_preference_order"] == [
        "PRIMARY_EXECUTION_VENUE_OR_BROKER_OFFICIAL_SPECIFICATION",
        "PRIMARY_EXECUTION_VENUE_OR_BROKER_MACHINE_READABLE_FEED",
        "REGULATED_OR_INSTITUTIONAL_MARKET_DATA_SOURCE",
        "INDEPENDENT_DOCUMENTED_MICROSTRUCTURE_SOURCE",
    ]


def test_no_external_source_is_selected_by_handoff() -> None:
    d = _load()

    assert d["selected_external_source"] is None
    assert d["selected_external_source_identity"] is None
    assert d["external_authority_evidence_identity"] is None


def test_no_transaction_cost_model_or_values_are_selected() -> None:
    d = _load()

    assert d["selected_cost_model"] is None
    assert d["selected_cost_values"] is None
    assert d["transaction_cost_value_selected"] is False
    assert d["transaction_cost_value_frozen"] is False


def test_no_cost_component_is_fabricated() -> None:
    d = _load()

    assert d["spread_value_fabricated"] is False
    assert d["commission_value_fabricated"] is False
    assert d["slippage_value_fabricated"] is False
    assert d["financing_value_fabricated"] is False


def test_prior_generation_cost_authority_remains_prohibited() -> None:
    d = _load()

    assert d["generation1_cost_authority_available"] is False
    assert d["generation2_cost_authority_available"] is False
    assert (
        d["prior_generation_cost_material_authoritative_for_g3"]
        is False
    )


def test_implementation_defaults_remain_non_authoritative() -> None:
    d = _load()

    assert d["implementation_defaults_used_as_authority"] is False
    assert d["implementation_zero_cost_default_authoritative"] is False
    assert d["implicit_zero_cost_assumption_allowed"] is False


def test_result_dependent_external_authority_selection_is_prohibited() -> None:
    d = _load()

    assert d["historical_outcome_evidence_used"] is False
    assert d["parameter_search_used"] is False
    assert d["profitability_conditioned_source_selection_allowed"] is False
    assert d["maximum_profitable_cost_search_allowed"] is False
    assert d["post_outcome_source_selection_allowed"] is False
    assert d["post_outcome_cost_value_selection_allowed"] is False


def test_other_two_execution_blockers_remain_unresolved() -> None:
    d = _load()

    assert d["position_sizing_magnitude_resolved"] is False
    assert d["timeout_maximum_holding_horizon_resolved"] is False


def test_exact_three_execution_blockers_remain() -> None:
    d = _load()

    assert d["remaining_unresolved_execution_fields"] == [
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 3


def test_handoff_does_not_authorize_execution() -> None:
    d = _load()

    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["direction_dependent_execution_authorized"] is False


def test_historical_evaluation_remains_unauthorized() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"


def test_validation_remains_fail_closed() -> None:
    d = _load()

    assert d["validation_mode"] == "FAIL_CLOSED"
