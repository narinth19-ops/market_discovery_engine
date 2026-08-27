import hashlib,json
from pathlib import Path
PATH=Path("docs/strategy-research/generation-3/69-generation-3-historical-evaluation-authorization-boundary.json")
def _load():
    assert PATH.exists(),f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())
def test_m69_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d=_load();c=d.pop("historical_evaluation_authorization_boundary_identity")
    assert c=="sha256:"+hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
def test_readiness_and_all_frozen_scientific_authorities_are_bound():
    d=_load()
    assert d["source_readiness_readjudication_identity"]=="sha256:851dc0ec79954809dbd386d30c0ff493db94f069854ebdf4ac08759ff0a2a4d5"
    assert d["source_position_sizing_resolution_identity"]=="sha256:bb4f5cc7735e78e93d99481e74a07135712c0decb52bbd123d4f979ffd91c271"
    assert d["source_cost_robustness_authority_identity"]=="sha256:98cf957a207b9a86218f743c1f69eb8a42b72da038a416ea0567703c97422e9a"
    assert d["source_timeout_resolution_identity"]=="sha256:8937b61813a2d0812725064bdf7936722ad7b54ab1c669dffbe22d09ed3f04d7"
def test_authorization_scope_is_exact():
    d=_load()
    assert d["historical_evaluation_authorized"] is True
    assert d["generation3_historical_evaluation"]=="AUTHORIZED_FOR_FROZEN_PRIMARY_SCIENTIFIC_ROBUSTNESS_EXPERIMENT_ONLY"
    assert d["authorized_strategy_scope"]=="COMPLETE_FROZEN_GENERATION3_FAMILY"
    assert d["authorized_cost_scenarios"]==["S00_EXPLICIT_ZERO","S01_SPREAD","S02_COMMISSION","S03_SLIPPAGE","S04_FINANCING","S05_JOINT"]
def test_frozen_timeout_and_position_sizing_are_exact():
    d=_load()
    assert d["position_sizing_magnitude"]=="0.001"
    assert d["timeout_maximum_holding_horizon"]==10 and d["timeout_unit"]=="bars"
def test_no_broker_or_live_claim_is_authorized():
    d=_load()
    assert d["broker_selected"] is False
    assert d["broker_specific_execution_claim_authorized"] is False
    assert d["live_execution_authorized"] is False
    assert d["generation3_execution_authorized"] is False
def test_optimization_and_sensitivity_remain_prohibited():
    d=_load()
    assert d["generation3_optimization"]=="NOT_AUTHORIZED"
    assert d["timeout_sensitivity_analysis_authorized"] is False
    assert d["cost_scenario_selection_or_removal_authorized"] is False
def test_no_results_are_produced_by_authorization_boundary():
    d=_load()
    assert d["generation3_historical_outcomes_evaluated"] is False
    assert d["generation3_historical_result_count"]==0
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
def test_separate_invocation_milestone_is_required():
    d=_load()
    assert d["separate_historical_evaluation_invocation_milestone_required"] is True
    assert d["authorization_must_predate_first_result"] is True
def test_broker_specific_cost_remains_deployment_only():
    d=_load()
    assert d["broker_specific_cost_authority_status"]=="UNRESOLVED_DEPLOYMENT_ONLY"
    assert d["broker_specific_cost_authority_required_for_authorized_scope"] is False
def test_boundary_is_frozen_and_fail_closed_to_exact_scope():
    d=_load()
    assert d["authorization_boundary_frozen"] is True
    assert d["validation_mode"]=="FAIL_CLOSED_TO_EXACT_AUTHORIZED_SCOPE"
