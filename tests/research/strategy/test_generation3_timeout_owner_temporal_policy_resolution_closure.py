import hashlib, json
from pathlib import Path
PATH=Path("docs/strategy-research/generation-3/67-generation-3-timeout-owner-temporal-policy-resolution-closure.json")
def _load():
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())
def test_m67_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d=_load();c=d.pop("timeout_owner_temporal_policy_resolution_closure_identity")
    assert c=="sha256:"+hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
def test_frozen_authority_is_bound():
    d=_load(); assert d["source_timeout_owner_temporal_policy_authority_freeze_identity"]=="sha256:7982ae0589709ddeeaacb17f0866ec0bfdf27047a0118915c43ca2d8aa59bae4"
def test_timeout_is_resolved_selected_and_frozen():
    d=_load()
    assert d["resolution_status"]=="RESOLVED_BY_FROZEN_GENERATION3_EXPLICIT_EX_ANTE_OWNER_TEMPORAL_POLICY"
    assert d["timeout_maximum_holding_horizon"]==10 and d["timeout_unit"]=="bars"
    assert d["timeout_value_selected"] is True and d["timeout_value_frozen"] is True
    assert d["timeout_maximum_holding_horizon_resolved"] is True
def test_new_g3_authority_not_generation1_is_source():
    d=_load()
    assert d["selected_authority"]=="GENERATION3_EXPLICIT_EX_ANTE_OWNER_TEMPORAL_POLICY_V1"
    assert d["generation1_10_bars_authority_status"]=="NON_AUTHORITATIVE_FOR_GENERATION3"
    assert d["numeric_equality_disposition"]=="NUMERICALLY_EQUAL_BUT_AUTHORITY_INDEPENDENT"
def test_historical_evaluation_blocker_is_removed_but_not_authorized():
    d=_load()
    assert d["historical_evaluation_blockers"]==[]
    assert d["historical_evaluation_blocker_count"]==0
    assert d["historical_readiness_readjudication_required"] is True
    assert d["generation3_historical_evaluation"]=="NOT_AUTHORIZED"
def test_only_primary_execution_deployment_blocker_remains():
    d=_load()
    assert d["remaining_primary_execution_blockers"]==["cost_accounting_transaction_cost_authority"]
    assert d["broker_specific_cost_is_historical_scientific_blocker"] is False
def test_other_frozen_authorities_are_preserved():
    d=_load()
    assert d["position_sizing_magnitude"]=="0.001"
    assert d["broker_agnostic_cost_robustness_status"]=="BROKER_AGNOSTIC_COST_ROBUSTNESS_AUTHORITY_FROZEN"
def test_closure_does_not_authorize_execution_or_optimization():
    d=_load()
    assert d["generation3_execution_authorized"] is False
    assert d["generation3_optimization"]=="NOT_AUTHORIZED"
    assert d["validation_mode"]=="FAIL_CLOSED"
