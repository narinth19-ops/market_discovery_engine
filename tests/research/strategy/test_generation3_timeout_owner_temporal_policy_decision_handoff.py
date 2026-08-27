import hashlib, json
from pathlib import Path

PATH=Path("docs/strategy-research/generation-3/64-generation-3-timeout-owner-temporal-policy-decision-handoff.json")
SCHEMA=["policy_owner_identity","policy_source_identity","policy_provenance","effective_date_or_validity_period","governed_execution_field","timeout_unit","timeout_maximum_holding_horizon_or_deterministic_formula","timeout_clock_start_semantics","timeout_exit_trigger_semantics","barrier_vs_timeout_precedence","exact_timestamp_or_bar_tie_handling","generation3_execution_mapping","complete_family_applicability_declaration","result_independence_declaration","pre_evaluation_freeze_declaration"]
def _load():
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())
def test_m64_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d=_load(); c=d.pop("timeout_owner_temporal_policy_decision_handoff_identity")
    assert c=="sha256:"+hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
def test_handoff_binds_m63_and_m62():
    d=_load()
    assert d["source_timeout_owner_temporal_policy_authority_contract_identity"]=="sha256:d196d678c3a249c895118cec7428ab4b8d7ed15d23285dced38d8f132ad4b2c5"
    assert d["source_historical_evaluation_readiness_adjudication_identity"]=="sha256:8412f6dfadd49d7bf9476ac73a923f475d4bc01a08678976b2e9f345e416049d"
def test_terminal_owner_decision_state_and_class_are_exact():
    d=_load()
    assert d["terminal_disposition"]=="OWNER_DECISION_REQUIRED"
    assert d["required_owner_authority_class"]=="GENERATION3_EXPLICIT_EX_ANTE_OWNER_TEMPORAL_POLICY"
    assert d["governed_execution_field"]=="timeout_maximum_holding_horizon"
def test_owner_decision_schema_is_exact(): assert _load()["owner_decision_required_fields"]==SCHEMA
def test_value_domain_and_temporal_semantics_are_fail_closed():
    d=_load()
    assert d["allowed_horizon_domain"]=="EXACTLY_ONE_POSITIVE_FINITE_HORIZON_OR_RESULT_INDEPENDENT_DETERMINISTIC_FORMULA"
    assert d["clock_start_exit_precedence_and_tie_semantics_must_be_explicit"] is True
    assert d["timeout_is_maximum_exposure_duration_not_profitability_target"] is True
def test_no_timeout_is_selected_or_frozen():
    d=_load()
    assert d["selected_timeout_maximum_holding_horizon"] is None
    assert d["timeout_value_selected"] is False
    assert d["timeout_value_frozen"] is False
    assert d["timeout_maximum_holding_horizon_resolved"] is False
def test_generation1_is_reference_only_and_numeric_match_would_be_coincidental():
    d=_load()
    assert d["generation1_timeout_reference"]=="10_SOURCE_BARS"
    assert d["generation1_10_bars_authority_status"]=="NON_AUTHORITATIVE_FOR_GENERATION3"
    assert d["future_numeric_equality_with_generation1_is_authority_evidence"] is False
def test_other_authorities_and_blockers_are_preserved():
    d=_load()
    assert d["position_sizing_magnitude"]=="0.001"
    assert d["broker_agnostic_cost_robustness_status"]=="BROKER_AGNOSTIC_COST_ROBUSTNESS_AUTHORITY_FROZEN"
    assert d["broker_specific_cost_authority_status"]=="UNRESOLVED_DEPLOYMENT_AND_BROKER_SPECIFIC_EXECUTION_BLOCKER"
    assert d["historical_evaluation_blockers"]==["timeout_maximum_holding_horizon"]
def test_handoff_remains_fail_closed():
    d=_load()
    assert d["generation3_historical_evaluation"]=="NOT_AUTHORIZED"
    assert d["generation3_optimization"]=="NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"]=="FAIL_CLOSED"
