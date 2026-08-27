import hashlib, json
from pathlib import Path

PATH = Path("docs/strategy-research/generation-3/58-generation-3-broker-agnostic-cost-robustness-boundary.json")

def _load():
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())

def test_m58_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d = _load(); claimed = d.pop("broker_agnostic_cost_robustness_boundary_identity")
    assert claimed == "sha256:" + hashlib.sha256(json.dumps(d, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
def test_binds_current_architecture_and_terminal_timeout():
    d = _load()
    assert d["source_cost_architecture_freeze_identity"] == "sha256:2adbe0a267a8e8ae0d703bd121398f6ce12ed27b221f9f1b4ccf556ec91be2be"
    assert d["source_timeout_authority_terminal_closure_identity"] == "sha256:0f7b414ca42151115bf9600cd810dd084e949dd613cabf076670b1fe6d5990d4"
def test_robustness_layer_is_admissible_but_not_broker_authority():
    d = _load()
    assert d["adjudication"] == "BROKER_AGNOSTIC_COST_ROBUSTNESS_SCIENTIFICALLY_ADMISSIBLE"
    assert d["authority_class"] == "BROKER_AGNOSTIC_COST_ROBUSTNESS"
    assert d["broker_specific_execution_authority_created"] is False
    assert d["broker_specific_realism_claim_allowed"] is False
def test_four_components_are_mandatory_and_no_silent_zero():
    d = _load()
    assert d["required_components"] == ["spread", "commission", "slippage", "financing"]
    assert d["allowed_component_dispositions"] == ["EXPLICITLY_STRESSED", "CONSERVATIVELY_BOUNDED", "NOT_APPLICABLE_DECLARED_SCENARIO", "UNRESOLVED"]
    assert d["silent_zero_allowed"] is False
def test_result_independent_preregistration_constraints_are_frozen():
    d = _load()
    assert d["historical_outcomes_inspected"] is False
    assert d["profitability_conditioned_selection_allowed"] is False
    assert d["break_even_or_maximum_profitable_cost_search_allowed"] is False
    assert d["scenario_removal_after_results_allowed"] is False
def test_other_authorities_and_blockers_are_preserved():
    d = _load()
    assert d["position_sizing_magnitude"] == "0.001"
    assert d["timeout_disposition"] == "FAIL_CLOSED_EXTERNAL_OR_OWNER_AUTHORITY_REQUIRED"
    assert d["remaining_unresolved_execution_fields"] == ["timeout_maximum_holding_horizon", "cost_accounting_transaction_cost_authority"]
def test_preflight_does_not_authorize_evaluation():
    d = _load()
    assert d["cost_robustness_scenario_family_frozen"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"] == "FAIL_CLOSED"
