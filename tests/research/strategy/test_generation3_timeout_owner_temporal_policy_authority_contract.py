import hashlib, json
from pathlib import Path

PATH=Path("docs/strategy-research/generation-3/63-generation-3-timeout-owner-temporal-policy-authority-contract.json")
def _load():
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())
def test_m63_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d=_load(); c=d.pop("timeout_owner_temporal_policy_authority_contract_identity")
    assert c=="sha256:"+hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
def test_current_timeout_and_readiness_chain_is_bound():
    d=_load()
    assert d["source_timeout_authority_terminal_closure_identity"]=="sha256:0f7b414ca42151115bf9600cd810dd084e949dd613cabf076670b1fe6d5990d4"
    assert d["source_historical_evaluation_readiness_adjudication_identity"]=="sha256:8412f6dfadd49d7bf9476ac73a923f475d4bc01a08678976b2e9f345e416049d"
def test_owner_class_is_admissible_without_weakening_requirement():
    d=_load()
    assert d["required_authority_class"]=="GENERATION3_NATIVE_MECHANISTIC_OR_EXTERNAL_TEMPORAL_POLICY"
    assert d["admissible_owner_authority_class"]=="GENERATION3_EXPLICIT_EX_ANTE_OWNER_TEMPORAL_POLICY"
    assert d["owner_class_compatibility"]=="ADMISSIBLE_EXPLICIT_EX_ANTE_POLICY_PATH_WITHIN_EXISTING_REQUIREMENT"
    assert d["existing_authority_requirement_weakened"] is False
def test_owner_policy_constraints_are_exact():
    d=_load()
    assert d["owner_policy_must_be_explicit"] is True
    assert d["owner_policy_must_be_result_independent"] is True
    assert d["owner_policy_must_cover_complete_frozen_family"] is True
    assert d["owner_policy_must_be_frozen_before_evaluation"] is True
def test_timeout_is_exposure_constraint_not_profit_target():
    d=_load()
    assert d["timeout_semantic_role"]=="MAXIMUM_EXPOSURE_DURATION_CONSTRAINT"
    assert d["timeout_may_be_profitability_target"] is False
def test_generation1_and_defaults_remain_non_authoritative():
    d=_load()
    assert d["generation1_timeout_reference"]=="10_SOURCE_BARS"
    assert d["generation1_10_bars_authority_status"]=="NON_AUTHORITATIVE_FOR_GENERATION3"
    assert d["implementation_defaults_may_supply_authority"] is False
def test_no_value_is_selected_or_frozen():
    d=_load()
    assert d["selected_timeout_maximum_holding_horizon"] is None
    assert d["timeout_value_selected"] is False
    assert d["timeout_value_frozen"] is False
def test_contract_remains_fail_closed():
    d=_load()
    assert d["historical_evaluation_blockers"]==["timeout_maximum_holding_horizon"]
    assert d["generation3_historical_evaluation"]=="NOT_AUTHORIZED"
    assert d["generation3_optimization"]=="NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"]=="FAIL_CLOSED"
