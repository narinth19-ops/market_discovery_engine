import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "42-generation-3-external-transaction-cost-evidence-intake-contract.json"
)

M39_IDENTITY = (
    "sha256:71b54ab0e0e1d48d40e32ad8c95a1fef01f68a81bc53d6c9f7533d16237038c4"
)
M40_IDENTITY = (
    "sha256:846572e5abe4570a0f505dd8a816385b1483fef1ccc068c4cf955f0c5123233d"
)
M41_IDENTITY = (
    "sha256:bbce84e8bcf7357305fd9a150b9e4c7499ca83a1fce6d72da51f6ac0418bbef1"
)

EXPECTED_COMPONENTS = [
    "spread",
    "commission",
    "slippage",
    "financing",
]

EXPECTED_SOURCE_HIERARCHY = [
    "PRIMARY_EXECUTION_VENUE_OR_BROKER_OFFICIAL_SPECIFICATION",
    "PRIMARY_EXECUTION_VENUE_OR_BROKER_MACHINE_READABLE_FEED",
    "REGULATED_OR_INSTITUTIONAL_MARKET_DATA_SOURCE",
    "INDEPENDENT_DOCUMENTED_MICROSTRUCTURE_SOURCE",
]

EXPECTED_BLOCKERS = [
    "position_sizing_magnitude",
    "timeout_maximum_holding_horizon",
    "cost_accounting_transaction_cost_authority",
]


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_external_transaction_cost_evidence_intake_contract_exists() -> None:
    assert PATH.exists()


def test_contract_binds_exact_frozen_predecessors() -> None:
    d = _load()

    assert (
        d["source_external_transaction_cost_authority_acquisition_contract_identity"]
        == M39_IDENTITY
    )
    assert (
        d["source_external_transaction_cost_source_identification_identity"]
        == M40_IDENTITY
    )
    assert (
        d["source_external_transaction_cost_authority_acquisition_handoff_identity"]
        == M41_IDENTITY
    )


def test_contract_governs_exact_transaction_cost_execution_field() -> None:
    d = _load()

    assert d["instrument"] == "XAUUSD"
    assert (
        d["execution_field"]
        == "cost_accounting_transaction_cost_authority"
    )


def test_exact_cost_components_are_required() -> None:
    d = _load()

    assert d["required_cost_components"] == EXPECTED_COMPONENTS


def test_frozen_source_hierarchy_is_preserved() -> None:
    d = _load()

    assert d["source_preference_order"] == EXPECTED_SOURCE_HIERARCHY


def test_intake_is_external_evidence_only() -> None:
    d = _load()

    assert d["external_evidence_required"] is True
    assert d["repository_native_evidence_sufficient"] is False
    assert d["external_evidence_intake_required"] is True


def test_instrument_identity_is_required_and_fixed() -> None:
    d = _load()

    requirements = d["evidence_package_requirements"]

    assert requirements["instrument_identity_required"] is True
    assert requirements["required_instrument"] == "XAUUSD"


def test_execution_context_and_source_identity_are_required() -> None:
    d = _load()

    requirements = d["evidence_package_requirements"]

    assert requirements["venue_or_execution_context_required"] is True
    assert requirements["source_identity_required"] is True
    assert requirements["source_provenance_required"] is True


def test_effective_period_and_acquisition_timestamp_are_required() -> None:
    d = _load()

    requirements = d["evidence_package_requirements"]

    assert requirements["effective_date_or_observation_period_required"] is True
    assert requirements["acquisition_timestamp_required"] is True


def test_immutable_evidence_identity_is_required() -> None:
    d = _load()

    requirements = d["evidence_package_requirements"]

    assert requirements["immutable_evidence_identity_required"] is True
    assert requirements["content_identity_required"] is True


def test_cost_units_and_accounting_mapping_are_required() -> None:
    d = _load()

    requirements = d["evidence_package_requirements"]

    assert requirements["cost_unit_definition_required"] is True
    assert requirements["execution_accounting_mapping_required"] is True


def test_result_independence_declaration_is_required() -> None:
    d = _load()

    requirements = d["evidence_package_requirements"]

    assert requirements["result_independence_declaration_required"] is True
    assert (
        requirements["generation3_historical_profitability_may_inform_source_selection"]
        is False
    )


def test_spread_evidence_rule_is_fail_closed() -> None:
    d = _load()

    spread = d["component_intake_rules"]["spread"]

    assert spread["required"] is True
    assert spread["unit_required"] is True
    assert spread["source_authority_required"] is True
    assert spread["single_favorable_snapshot_allowed"] is False


def test_commission_evidence_rule_is_fail_closed() -> None:
    d = _load()

    commission = d["component_intake_rules"]["commission"]

    assert commission["required"] is True
    assert commission["applicability_rule_required"] is True
    assert commission["explicit_zero_requires_source_authority"] is True
    assert commission["implicit_zero_allowed"] is False


def test_slippage_evidence_rule_is_fail_closed() -> None:
    d = _load()

    slippage = d["component_intake_rules"]["slippage"]

    assert slippage["required"] is True
    assert slippage["methodology_or_external_authority_required"] is True
    assert slippage["implementation_default_allowed"] is False
    assert slippage["profitability_calibration_allowed"] is False


def test_financing_evidence_rule_is_fail_closed() -> None:
    d = _load()

    financing = d["component_intake_rules"]["financing"]

    assert financing["required"] is True
    assert financing["applicability_rule_required"] is True
    assert financing["explicit_zero_requires_source_authority"] is True
    assert financing["implicit_zero_allowed"] is False


def test_missing_required_evidence_cannot_be_silently_defaulted() -> None:
    d = _load()

    assert d["missing_required_evidence_behavior"] == "FAIL_CLOSED"
    assert d["partial_evidence_may_authorize_cost_resolution"] is False
    assert d["implicit_zero_cost_substitution_allowed"] is False


def test_prior_generation_and_implementation_defaults_are_not_authority() -> None:
    d = _load()

    assert d["generation1_cost_authority_may_substitute"] is False
    assert d["generation2_cost_authority_may_substitute"] is False
    assert d["implementation_defaults_may_substitute"] is False


def test_result_dependent_cost_authority_creation_is_prohibited() -> None:
    d = _load()

    assert d["historical_outcome_evidence_may_create_cost_authority"] is False
    assert d["profitability_conditioned_source_selection_allowed"] is False
    assert d["maximum_profitable_cost_search_allowed"] is False
    assert d["parameter_search_used"] is False


def test_contract_does_not_itself_supply_external_evidence() -> None:
    d = _load()

    assert d["submitted_external_evidence_package"] is None
    assert d["validated_external_evidence_identity"] is None
    assert d["selected_external_source"] is None
    assert d["selected_cost_model"] is None
    assert d["selected_cost_values"] is None


def test_contract_does_not_numerically_resolve_transaction_costs() -> None:
    d = _load()

    assert d["transaction_cost_authority_numerically_resolved"] is False
    assert d["transaction_cost_value_selected"] is False
    assert d["transaction_cost_value_frozen"] is False


def test_actual_evidence_requires_later_validation_and_freeze() -> None:
    d = _load()

    assert d["actual_evidence_validation_required"] is True
    assert d["actual_evidence_identity_freeze_required"] is True
    assert d["numerical_sufficiency_adjudication_required"] is True
    assert d["transaction_cost_blocker_resolution_requires_later_milestone"] is True


def test_exact_three_execution_blockers_remain() -> None:
    d = _load()

    assert d["remaining_unresolved_execution_fields"] == EXPECTED_BLOCKERS
    assert d["remaining_unresolved_execution_field_count"] == 3


def test_other_two_execution_blockers_are_outside_m42_scope() -> None:
    d = _load()

    assert d["position_sizing_magnitude_resolved_by_this_contract"] is False
    assert d["timeout_maximum_holding_horizon_resolved_by_this_contract"] is False


def test_intake_contract_does_not_authorize_execution() -> None:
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
