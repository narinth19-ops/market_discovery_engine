import hashlib, json
from pathlib import Path

PATH=Path("docs/strategy-research/generation-3/62-generation-3-historical-evaluation-readiness-adjudication.json")
def _load():
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())
def test_m62_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d=_load(); c=d.pop("historical_evaluation_readiness_adjudication_identity")
    assert c=="sha256:"+hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
def test_m61_boundary_is_bound():
    assert _load()["source_historical_evaluation_scientific_boundary_identity"]=="sha256:adffd1bd17a921dd7bdda740ad77b66181978611ae160763296b68ea2f3d9cc7"
def test_exact_scientific_prerequisites_are_adjudicated():
    assert _load()["scientific_historical_evaluation_prerequisites"]=={
        "position_sizing_magnitude":{"status":"SATISFIED","authority":"GENERATION3_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY_V1","value":"0.001"},
        "broker_agnostic_cost_robustness":{"status":"SATISFIED","authority_identity":"sha256:98cf957a207b9a86218f743c1f69eb8a42b72da038a416ea0567703c97422e9a"},
        "timeout_maximum_holding_horizon":{"status":"UNSATISFIED","authority":None,"value":None},
    }
def test_terminal_state_is_blocked_only_by_timeout():
    d=_load()
    assert d["terminal_state"]=="HISTORICAL_EVALUATION_BLOCKED_ONLY_BY_TIMEOUT_AUTHORITY"
    assert d["historical_evaluation_blockers"]==["timeout_maximum_holding_horizon"]
    assert d["historical_evaluation_blocker_count"]==1
def test_broker_specific_cost_is_deployment_only():
    d=_load()
    assert d["HISTORICAL_ROBUSTNESS_EVALUATION_REQUIRES_BROKER_SPECIFIC_COST_AUTHORITY"] is False
    assert d["broker_specific_cost_authority_status"]=="UNRESOLVED_DEPLOYMENT_AND_BROKER_SPECIFIC_EXECUTION_BLOCKER"
    assert d["broker_selected"] is False
def test_timeout_remains_unresolved_without_fabrication():
    d=_load()
    assert d["HISTORICAL_ROBUSTNESS_EVALUATION_REQUIRES_TIMEOUT_AUTHORITY"] is True
    assert d["selected_timeout_maximum_holding_horizon"] is None
    assert d["timeout_value_selected"] is False
    assert d["timeout_value_frozen"] is False
def test_primary_execution_blockers_remain_two():
    d=_load()
    assert d["remaining_primary_execution_blockers"]==["timeout_maximum_holding_horizon","cost_accounting_transaction_cost_authority"]
    assert d["remaining_primary_execution_blocker_count"]==2
def test_authorization_state_is_fail_closed():
    d=_load()
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"]=="NOT_AUTHORIZED"
    assert d["generation3_optimization"]=="NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"]=="FAIL_CLOSED"
