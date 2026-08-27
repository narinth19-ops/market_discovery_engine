import hashlib, json
from pathlib import Path

PATH=Path("docs/strategy-research/generation-3/61-generation-3-historical-evaluation-scientific-boundary.json")
def _load():
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())
def test_m61_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d=_load(); c=d.pop("historical_evaluation_scientific_boundary_identity")
    assert c=="sha256:"+hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
def test_frozen_execution_and_robustness_authorities_are_bound():
    d=_load()
    assert d["source_execution_assignment_schema_identity"]=="sha256:9bfcbf2852f6be0f5229ed6301a9ae6e72656b91003c83e31f4af20dbe7d9343"
    assert d["source_cost_robustness_authority_freeze_identity"]=="sha256:98cf957a207b9a86218f743c1f69eb8a42b72da038a416ea0567703c97422e9a"
    assert d["source_timeout_authority_terminal_closure_identity"]=="sha256:0f7b414ca42151115bf9600cd810dd084e949dd613cabf076670b1fe6d5990d4"
def test_broker_specific_cost_is_not_required_for_scientific_robustness():
    d=_load()
    assert d["HISTORICAL_ROBUSTNESS_EVALUATION_REQUIRES_BROKER_SPECIFIC_COST_AUTHORITY"] is False
    assert d["broker_agnostic_cost_robustness_sufficient_for_scientific_cost_boundary"] is True
    assert d["broker_specific_cost_authority_classification"]=="DEPLOYMENT_AND_BROKER_SPECIFIC_CLAIM_BLOCKER_ONLY"
def test_timeout_is_structurally_required():
    d=_load()
    assert d["HISTORICAL_ROBUSTNESS_EVALUATION_REQUIRES_TIMEOUT_AUTHORITY"] is True
    assert d["timeout_requirement_basis"]=="FROZEN_EXECUTION_SCHEMA_REQUIRES_ONE_MAXIMUM_HOLDING_HORIZON_TO_DETERMINISTICALLY_CLOSE_UNRESOLVED_TRADES"
    assert d["timeout_authority_available"] is False
def test_blocker_classification_is_exact():
    assert _load()["blocker_classification"]=={
        "timeout_maximum_holding_horizon":"HISTORICAL_EVALUATION_AND_EXECUTION_BLOCKER",
        "cost_accounting_transaction_cost_authority":"BROKER_SPECIFIC_EXECUTION_AND_DEPLOYMENT_BLOCKER_NOT_SCIENTIFIC_ROBUSTNESS_BLOCKER",
    }
def test_position_sizing_is_preserved():
    d=_load(); assert d["position_sizing_magnitude"]=="0.001" and d["position_sizing_frozen"] is True
def test_no_results_or_optimization_were_used():
    d=_load()
    assert d["historical_outcomes_inspected"] is False
    assert d["parameter_search_used"] is False
    assert d["generation3_optimization"]=="NOT_AUTHORIZED"
def test_boundary_does_not_authorize_evaluation_or_execution():
    d=_load()
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"]=="NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"]=="FAIL_CLOSED"
