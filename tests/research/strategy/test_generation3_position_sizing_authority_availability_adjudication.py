import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "45-generation-3-position-sizing-authority-availability-adjudication.json"
)

M33_IDENTITY = (
    "sha256:ab6f5928e15d169be71e6bab4871ca595d3c4b9d00e92257fba2c387777950fe"
)

M38_IDENTITY = (
    "sha256:c014e0cbf6bec424bf288225cec27979352fdfa33b57f37e5680d476903ff1a2"
)

M44_IDENTITY = (
    "sha256:b5aeee943c099f177f9d32e52be2820ff073a43a5b96fae8c87cd9326587268b"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_position_sizing_authority_availability_adjudication_exists() -> None:
    assert PATH.exists()


def test_adjudication_binds_exact_frozen_predecessors() -> None:
    d = _load()

    assert (
        d["source_native_scale_authority_adjudication_identity"]
        == M33_IDENTITY
    )
    assert (
        d["source_execution_resolution_terminal_closure_identity"]
        == M38_IDENTITY
    )
    assert (
        d["source_position_sizing_authority_acquisition_contract_identity"]
        == M44_IDENTITY
    )


def test_exact_position_sizing_execution_field_is_governed() -> None:
    d = _load()

    assert d["execution_field"] == "position_sizing_magnitude"


def test_required_authority_class_remains_exact() -> None:
    d = _load()

    assert (
        d["required_authority_class"]
        == "EXPLICIT_EX_ANTE_OWNER_OR_EXTERNAL_CAPITAL_SCALE_POLICY"
    )


def test_admissible_authority_classes_remain_exact() -> None:
    d = _load()

    assert d["admissible_authority_classes"] == [
        "EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY",
        "EXTERNAL_CAPITAL_SCALE_POLICY",
    ]


def test_repository_native_owner_authority_is_not_available() -> None:
    d = _load()

    assert d["repository_native_owner_capital_policy_available"] is False
    assert d["identified_owner_capital_policy_identity"] is None


def test_repository_native_external_scale_authority_is_not_available() -> None:
    d = _load()

    assert d["repository_native_external_capital_scale_policy_available"] is False
    assert d["identified_external_capital_scale_policy_identity"] is None


def test_no_admissible_position_sizing_authority_is_available() -> None:
    d = _load()

    assert d["admissible_position_sizing_authority_available"] is False
    assert d["selected_position_sizing_authority_class"] is None
    assert d["selected_position_sizing_authority_identity"] is None


def test_availability_status_is_explicitly_blocked() -> None:
    d = _load()

    assert (
        d["position_sizing_authority_availability_status"]
        == "POSITION_SIZING_AUTHORITY_NOT_AVAILABLE"
    )
    assert (
        d["unblocking_authority_required"]
        == "EXPLICIT_OWNER_OR_EXTERNAL_AUTHORITY_REQUIRED"
    )


def test_position_sizing_magnitude_remains_unresolved() -> None:
    d = _load()

    assert d["position_sizing_magnitude_resolved"] is False
    assert d["position_sizing_value_selected"] is False
    assert d["position_sizing_value_frozen"] is False
    assert d["selected_position_sizing_magnitude"] is None


def test_generation2_target_risk_remains_non_authoritative() -> None:
    d = _load()

    assert d["generation2_target_risk_fraction_reference"] == "0.001"
    assert d["generation2_target_risk_fraction_authoritative_for_g3"] is False


def test_generation2_and_generation2c_values_cannot_substitute() -> None:
    d = _load()

    assert d["prior_generation_position_sizing_may_substitute"] is False
    assert d["generation2_execution_precedent_may_supply_authority"] is False


def test_implementation_defaults_cannot_supply_authority() -> None:
    d = _load()

    assert d["implementation_defaults_may_supply_authority"] is False
    assert d["unit_position_default_may_supply_authority"] is False


def test_historical_profitability_cannot_create_authority() -> None:
    d = _load()

    assert d["historical_profitability_may_determine_position_size"] is False
    assert d["historical_outcomes_may_create_scale_authority"] is False


def test_parameter_search_cannot_create_position_sizing_authority() -> None:
    d = _load()

    assert d["position_size_parameter_search_allowed"] is False
    assert d["sharpe_optimization_for_position_size_allowed"] is False
    assert d["drawdown_calibration_for_position_size_allowed"] is False
    assert d["break_even_sizing_search_allowed"] is False


def test_future_authority_must_be_result_independent() -> None:
    d = _load()

    assert d["future_authority_result_independence_required"] is True
    assert d["future_authority_pre_evaluation_freeze_required"] is True
    assert d["future_authority_immutable_identity_required"] is True


def test_future_authority_must_supply_required_policy_semantics() -> None:
    d = _load()

    assert d["future_authority_required_fields"] == [
        "governed_execution_field",
        "policy_owner_or_issuer_identity",
        "policy_source_identity",
        "policy_provenance",
        "effective_date_or_validity_period",
        "capital_base_definition",
        "sizing_unit",
        "sizing_magnitude_or_deterministic_formula",
        "applicable_bounds_or_caps",
        "generation3_execution_mapping",
        "immutable_policy_identity",
        "result_independence_declaration",
        "pre_historical_evaluation_freeze",
    ]


def test_other_two_execution_blockers_remain_outside_m45_scope() -> None:
    d = _load()

    assert d["timeout_maximum_holding_horizon_resolved_by_this_adjudication"] is False
    assert (
        d["cost_accounting_transaction_cost_authority_resolved_by_this_adjudication"]
        is False
    )


def test_exact_three_execution_blockers_remain() -> None:
    d = _load()

    assert d["remaining_unresolved_execution_fields"] == [
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 3


def test_adjudication_does_not_authorize_execution_assignment() -> None:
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
