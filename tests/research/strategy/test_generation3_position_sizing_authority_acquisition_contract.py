import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "44-generation-3-position-sizing-authority-acquisition-contract.json"
)

M33_ID = (
    "sha256:ab6f5928e15d169be71aacd2e22bb9bfc6b4452fd"
    if False
    else "sha256:ab6f5928e15d169be71e6bab4871ca595d3c4b9d00e92257fba2c387777950fe"
)

M35_ID = (
    "sha256:df4a12e333181db3a7629c0b368b4049a9e62b0868c040214c67cf6e73b56bdd"
)

M38_ID = (
    "sha256:c014e0cbf6bec424bf288225cec27979352fdfa33b57f37e5680d476903ff1a2"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_position_sizing_authority_acquisition_contract_exists() -> None:
    assert PATH.exists()


def test_contract_binds_exact_frozen_predecessors() -> None:
    d = _load()

    assert (
        d["source_native_scale_authority_adjudication_identity"]
        == M33_ID
    )
    assert (
        d["source_explicit_execution_value_resolution_closure_identity"]
        == M35_ID
    )
    assert (
        d["source_execution_resolution_terminal_closure_identity"]
        == M38_ID
    )


def test_contract_governs_exact_position_sizing_field() -> None:
    d = _load()

    assert d["execution_field"] == "position_sizing_magnitude"
    assert (
        d["required_authority_class"]
        == "EXPLICIT_EX_ANTE_OWNER_OR_EXTERNAL_CAPITAL_SCALE_POLICY"
    )


def test_position_sizing_remains_unresolved() -> None:
    d = _load()

    assert d["position_sizing_magnitude_resolved"] is False
    assert d["selected_position_sizing_magnitude"] is None
    assert d["position_sizing_value_selected"] is False
    assert d["position_sizing_value_frozen"] is False


def test_owner_policy_is_admissible_authority_class() -> None:
    d = _load()

    assert (
        "EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY"
        in d["admissible_authority_classes"]
    )


def test_external_capital_policy_is_admissible_authority_class() -> None:
    d = _load()

    assert (
        "EXTERNAL_CAPITAL_SCALE_POLICY"
        in d["admissible_authority_classes"]
    )


def test_required_policy_fields_are_exact() -> None:
    d = _load()

    assert d["required_policy_fields"] == [
        "execution_field",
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
        "pre_evaluation_freeze",
    ]


def test_capital_base_definition_is_required() -> None:
    d = _load()

    assert d["capital_base_definition_required"] is True


def test_sizing_unit_is_required() -> None:
    d = _load()

    assert d["sizing_unit_required"] is True


def test_magnitude_or_deterministic_formula_is_required() -> None:
    d = _load()

    assert d["sizing_magnitude_or_deterministic_formula_required"] is True


def test_generation3_mapping_is_required() -> None:
    d = _load()

    assert d["generation3_execution_mapping_required"] is True


def test_policy_identity_must_be_immutable() -> None:
    d = _load()

    assert d["immutable_policy_identity_required"] is True


def test_policy_must_predate_historical_evaluation() -> None:
    d = _load()

    assert d["pre_evaluation_freeze_required"] is True
    assert d["policy_must_predate_historical_evaluation"] is True


def test_generation2_target_risk_is_not_authority() -> None:
    d = _load()

    assert d["generation2_target_risk_fraction_reference"] == "0.001"
    assert d["generation2_target_risk_fraction_authoritative_for_g3"] is False


def test_implementation_defaults_are_not_authority() -> None:
    d = _load()

    assert d["implementation_defaults_may_supply_authority"] is False
    assert d["unit_position_default_may_supply_authority"] is False


def test_historical_profitability_cannot_determine_size() -> None:
    d = _load()

    assert d["historical_profitability_may_determine_size"] is False
    assert d["historical_return_optimization_allowed"] is False
    assert d["historical_sharpe_optimization_allowed"] is False
    assert d["historical_drawdown_calibration_allowed"] is False


def test_parameter_search_cannot_determine_size() -> None:
    d = _load()

    assert d["position_size_parameter_search_allowed"] is False
    assert d["break_even_sizing_search_allowed"] is False


def test_contract_does_not_resolve_other_two_blockers() -> None:
    d = _load()

    assert d["timeout_maximum_holding_horizon_resolved_by_this_contract"] is False
    assert (
        d["cost_accounting_transaction_cost_authority_resolved_by_this_contract"]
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


def test_contract_terminal_state_requires_authority_acquisition() -> None:
    d = _load()

    assert (
        d["position_sizing_authority_status"]
        == "POSITION_SIZING_AUTHORITY_ACQUISITION_REQUIRED"
    )
    assert d["authority_acquisition_required"] is True


def test_contract_does_not_authorize_execution() -> None:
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
