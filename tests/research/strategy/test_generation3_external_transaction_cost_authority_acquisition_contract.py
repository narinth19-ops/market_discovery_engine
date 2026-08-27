import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "39-generation-3-external-transaction-cost-authority-acquisition-contract.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_external_transaction_cost_authority_acquisition_contract_exists() -> None:
    assert PATH.exists()


def test_contract_binds_terminal_execution_resolution_chain() -> None:
    d = _load()

    assert d["source_execution_resolution_terminal_closure_identity"] == (
        "sha256:c014e0cbf6bec424bf288225cec27979352fdfa33b57f37e5680d476903ff1a2"
    )
    assert d["source_transaction_cost_authority_resolution_closure_identity"] == (
        "sha256:c2c6028b0f02033670fd7e9f5cba0d12b27fb05f525af17ba6ef2b972c79575b"
    )
    assert d[
        "source_transaction_cost_authority_availability_adjudication_identity"
    ] == (
        "sha256:0cd576dfc0f5824a437799fd8e4da35ae3ff4a3a37cbc0b807d06519cab88d27"
    )


def test_contract_governs_exact_transaction_cost_field() -> None:
    d = _load()

    assert d["execution_field"] == (
        "cost_accounting_transaction_cost_authority"
    )
    assert d["authority_class"] == (
        "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"
    )


def test_exact_cost_components_are_required() -> None:
    d = _load()

    assert d["required_cost_components"] == [
        "spread",
        "commission",
        "slippage",
        "financing",
    ]


def test_instrument_is_fixed_before_source_selection() -> None:
    d = _load()

    assert d["instrument"] == "XAUUSD"
    assert d["instrument_identity_frozen_before_source_selection"] is True


def test_source_selection_must_be_result_free() -> None:
    d = _load()

    assert d["source_selection_must_precede_historical_evaluation"] is True
    assert d["historical_outcome_evidence_may_inform_source_selection"] is False
    assert d["profitability_may_inform_source_selection"] is False
    assert d["maximum_tolerable_cost_search_allowed"] is False
    assert d["post_outcome_source_substitution_allowed"] is False


def test_source_hierarchy_is_frozen_before_values_are_observed() -> None:
    d = _load()

    assert d["source_hierarchy_frozen_before_cost_value_observation"] is True

    assert d["source_preference_order"] == [
        "PRIMARY_EXECUTION_VENUE_OR_BROKER_OFFICIAL_SPECIFICATION",
        "PRIMARY_EXECUTION_VENUE_OR_BROKER_MACHINE_READABLE_FEED",
        "REGULATED_OR_INSTITUTIONAL_MARKET_DATA_SOURCE",
        "INDEPENDENT_DOCUMENTED_MICROSTRUCTURE_SOURCE",
    ]


def test_source_must_identify_execution_context() -> None:
    d = _load()

    assert d["source_identity_required"] is True
    assert d["source_provenance_required"] is True
    assert d["venue_or_execution_context_required"] is True
    assert d["instrument_identity_required"] is True
    assert d["timestamp_or_effective_period_required"] is True


def test_cost_units_and_mapping_are_required() -> None:
    d = _load()

    assert d["cost_unit_definition_required"] is True
    assert d["execution_accounting_mapping_required"] is True
    assert d["round_trip_semantics_required"] is True
    assert d["entry_cost_mapping_required"] is True
    assert d["exit_cost_mapping_required"] is True


def test_spread_authority_requires_ex_ante_rule() -> None:
    d = _load()

    spread = d["component_acquisition_rules"]["spread"]

    assert spread["required"] is True
    assert spread["historical_strategy_results_may_inform_value"] is False
    assert spread["single_favorable_snapshot_allowed"] is False
    assert spread["effective_period_or_sampling_rule_required"] is True


def test_commission_authority_requires_explicit_applicability() -> None:
    d = _load()

    commission = d["component_acquisition_rules"]["commission"]

    assert commission["required"] is True
    assert commission["explicit_zero_requires_source_authority"] is True
    assert commission["implicit_zero_allowed"] is False


def test_slippage_authority_requires_methodology() -> None:
    d = _load()

    slippage = d["component_acquisition_rules"]["slippage"]

    assert slippage["required"] is True
    assert slippage["methodology_or_external_authority_required"] is True
    assert slippage["implementation_default_allowed"] is False
    assert slippage["profitability_calibration_allowed"] is False


def test_financing_authority_requires_applicability_rule() -> None:
    d = _load()

    financing = d["component_acquisition_rules"]["financing"]

    assert financing["required"] is True
    assert financing["applicability_rule_required"] is True
    assert financing["explicit_zero_requires_source_authority"] is True


def test_missing_component_behavior_is_fail_closed() -> None:
    d = _load()

    assert d["partial_cost_authority_allowed"] is False
    assert d["missing_required_component_behavior"] == "FAIL_CLOSED"
    assert d["implicit_zero_cost_assumption_allowed"] is False


def test_prior_generation_and_implementation_defaults_are_not_authority() -> None:
    d = _load()

    assert d["generation1_cost_authority_may_be_inherited"] is False
    assert d["generation2_cost_authority_may_be_inherited"] is False
    assert d["implementation_defaults_may_supply_cost_authority"] is False


def test_contract_does_not_select_any_external_source_or_values() -> None:
    d = _load()

    assert d["selected_external_source"] is None
    assert d["selected_external_source_identity"] is None
    assert d["selected_cost_model"] is None
    assert d["selected_cost_values"] is None
    assert d["transaction_cost_value_selected"] is False
    assert d["transaction_cost_value_frozen"] is False


def test_contract_does_not_resolve_other_two_blockers() -> None:
    d = _load()

    assert d["remaining_unresolved_execution_fields"] == [
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 3


def test_execution_remains_fail_closed() -> None:
    d = _load()

    assert d["validation_mode"] == "FAIL_CLOSED"
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
