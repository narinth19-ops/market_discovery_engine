import hashlib, json
from pathlib import Path

PATH=Path("docs/strategy-research/generation-3/60-generation-3-broker-agnostic-cost-robustness-authority-freeze.json")
def _load():
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())
def test_m60_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d=_load(); claimed=d.pop("broker_agnostic_cost_robustness_authority_freeze_identity")
    assert claimed=="sha256:"+hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
def test_exact_boundary_and_scenario_family_are_bound():
    d=_load()
    assert d["source_broker_agnostic_cost_robustness_boundary_identity"]=="sha256:e559e8eea7255742648883b7fb731de63654b6745f436927a540bc6b2bd32f61"
    assert d["source_broker_agnostic_cost_scenario_family_contract_identity"]=="sha256:b2159f58913c0e2228f6b0fb66bd114e41bb04ff851903f901c99dd659444124"
def test_terminal_robustness_disposition_is_frozen():
    d=_load()
    assert d["terminal_disposition"]=="BROKER_AGNOSTIC_COST_ROBUSTNESS_AUTHORITY_FROZEN"
    assert d["authority_class"]=="BROKER_AGNOSTIC_COST_ROBUSTNESS"
    assert d["scenario_family_frozen"] is True
    assert d["scenario_count"]==6
def test_four_component_statuses_are_exact():
    assert _load()["component_statuses"]=={"spread":"EXPLICITLY_STRESSED","commission":"EXPLICITLY_STRESSED","slippage":"EXPLICITLY_STRESSED","financing":"EXPLICITLY_STRESSED"}
def test_no_numeric_broker_cost_or_broker_is_selected():
    d=_load()
    assert d["broker_selected"] is False
    assert d["broker_specific_cost_values_selected"] is False
    assert d["broker_specific_execution_authority_resolved"] is False
    assert d["live_executability_claimed"] is False
def test_position_sizing_and_timeout_are_unchanged():
    d=_load()
    assert d["position_sizing_magnitude"]=="0.001" and d["position_sizing_frozen"] is True
    assert d["timeout_disposition"]=="FAIL_CLOSED_EXTERNAL_OR_OWNER_AUTHORITY_REQUIRED"
    assert d["timeout_maximum_holding_horizon_resolved"] is False
def test_primary_execution_blockers_remain_exact():
    d=_load()
    assert d["remaining_unresolved_execution_fields"]==["timeout_maximum_holding_horizon","cost_accounting_transaction_cost_authority"]
    assert d["remaining_unresolved_execution_field_count"]==2
def test_historical_evaluation_and_execution_remain_unauthorized():
    d=_load()
    assert d["cost_robustness_historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"]=="NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"]=="FAIL_CLOSED"
