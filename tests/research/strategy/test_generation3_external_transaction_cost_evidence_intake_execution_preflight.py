import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "54-generation-3-external-transaction-cost-evidence-intake-execution-preflight.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_m54_preflight_exists() -> None:
    assert PATH.exists()


def test_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("external_transaction_cost_evidence_intake_execution_preflight_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_preflight_binds_frozen_m42_and_m43() -> None:
    d = _load()
    assert d["source_external_transaction_cost_evidence_intake_contract_identity"] == "sha256:7df412541f9281ee93ac6007f24c65bff0ac88ae95ef2c125e93ab76335a21b8"
    assert d["source_external_transaction_cost_evidence_availability_adjudication_identity"] == "sha256:e6d6fbcb860e989a2b7a5b564b0136803b66b2ce9c7ce3db0ea9650885e280aa"


def test_real_execution_context_is_required_and_not_invented() -> None:
    d = _load()
    assert d["required_owner_execution_context_inputs"] == [
        "intended_broker_or_venue_identity",
        "account_type_and_account_jurisdiction_if_applicable",
        "exact_xauusd_instrument_or_symbol_specification",
    ]
    assert d["owner_execution_context_available"] is False
    assert d["selected_broker_or_venue"] is None
    assert d["selected_account_type"] is None
    assert d["selected_instrument_specification"] is None


def test_external_evidence_schema_is_complete() -> None:
    d = _load()
    assert d["required_external_evidence_fields"] == [
        "broker_or_venue_identity",
        "account_type",
        "instrument_identity_and_symbol",
        "contract_size_lot_tick_and_value_semantics",
        "quote_currency_and_price_precision",
        "spread_semantics_source_and_observation_rule",
        "commission_schedule_and_application_rule",
        "financing_or_swap_treatment_and_application_rule",
        "effective_date_or_observation_period",
        "source_identity_and_provenance",
        "immutable_content_identity",
        "execution_accounting_mapping",
        "result_independence_declaration",
    ]


def test_quoted_facts_are_distinguished_from_empirical_assumptions() -> None:
    d = _load()
    assert d["evidence_classification"]["quoted_or_contractual_facts"] == [
        "instrument_and_contract_specification",
        "commission_schedule",
        "financing_or_swap_schedule_and_rules",
        "broker_defined_spread_semantics_if_published",
    ]
    assert d["evidence_classification"]["empirical_or_methodological_assumptions"] == [
        "observed_spread_distribution_or_sampling_rule",
        "slippage_model_or_distribution",
    ]


def test_all_cost_components_remain_required() -> None:
    d = _load()
    assert d["required_cost_components"] == ["spread", "commission", "slippage", "financing"]
    assert d["explicit_zero_requires_source_authority"] == ["commission", "financing"]


def test_slippage_remains_fail_closed_without_admissible_authority() -> None:
    d = _load()
    assert d["slippage_disposition"] == "UNRESOLVED_EXTERNAL_OR_SEPARATELY_PREREGISTERED_CONSERVATIVE_POLICY_REQUIRED"
    assert d["slippage_implementation_default_allowed"] is False
    assert d["slippage_profitability_calibration_allowed"] is False
    assert d["owner_slippage_policy_permitted_only_if_existing_contracts_allow_authority_class"] is True


def test_no_cost_source_model_or_value_is_selected() -> None:
    d = _load()
    assert d["submitted_external_evidence_package"] is None
    assert d["selected_external_source"] is None
    assert d["selected_cost_model"] is None
    assert d["selected_cost_values"] is None
    assert d["transaction_cost_authority_resolved"] is False


def test_position_sizing_is_preserved_and_timeout_is_out_of_scope() -> None:
    d = _load()
    assert d["position_sizing_magnitude"] == "0.001"
    assert d["position_sizing_authority"] == "GENERATION3_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY_V1"
    assert d["position_sizing_immutable"] is True
    assert d["timeout_maximum_holding_horizon_status"] == "UNRESOLVED_OUT_OF_SCOPE"


def test_exact_two_blockers_remain() -> None:
    d = _load()
    assert d["remaining_unresolved_execution_fields"] == [
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 2


def test_boundary_and_fail_closed_state_are_explicit() -> None:
    d = _load()
    assert d["terminal_preflight_disposition"] == "OWNER_OR_EXTERNAL_EXECUTION_CONTEXT_AND_EVIDENCE_REQUIRED"
    assert d["minimum_next_action"] == "OBTAIN_OWNER_EXECUTION_CONTEXT_THEN_ACQUIRE_AND_VALIDATE_EXTERNAL_EVIDENCE"
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"] == "FAIL_CLOSED"
