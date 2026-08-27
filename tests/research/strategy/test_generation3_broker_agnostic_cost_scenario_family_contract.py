import hashlib, json
from decimal import Decimal
from pathlib import Path

PATH = Path("docs/strategy-research/generation-3/59-generation-3-broker-agnostic-cost-scenario-family-contract.json")

def _load():
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())
def test_m59_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d=_load(); claimed=d.pop("broker_agnostic_cost_scenario_family_contract_identity")
    assert claimed == "sha256:"+hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
def test_contract_binds_m58():
    assert _load()["source_broker_agnostic_cost_robustness_boundary_identity"] == "sha256:e559e8eea7255742648883b7fb731de63654b6745f436927a540bc6b2bd32f61"
def test_unit_and_additive_mapping_are_exact():
    d=_load()
    assert d["cost_unit"] == "fraction_of_full_trade_risk_budget_per_completed_trade"
    assert d["accounting_mapping"] == "net_return = gross_return - target_risk_fraction * (spread + commission + slippage + financing)"
    assert d["target_risk_fraction"] == "0.001"
def test_scenario_order_and_values_are_exact():
    d=_load(); scenarios=d["ordered_scenarios"]
    assert [s["scenario_id"] for s in scenarios] == ["S00_EXPLICIT_ZERO", "S01_SPREAD", "S02_COMMISSION", "S03_SLIPPAGE", "S04_FINANCING", "S05_JOINT"]
    expected=[("0","0","0","0"),("0.25","0","0","0"),("0","0.25","0","0"),("0","0","0.25","0"),("0","0","0","0.25"),("0.25","0.25","0.25","0.25")]
    assert [tuple(s["components"][k]["value"] for k in ["spread","commission","slippage","financing"]) for s in scenarios] == expected
    for s in scenarios:
        total=sum(Decimal(s["components"][k]["value"]) for k in ["spread","commission","slippage","financing"])
        assert total == Decimal(s["total_cost_units"])
def test_every_component_and_zero_is_explicit():
    for s in _load()["ordered_scenarios"]:
        assert list(s["components"]) == ["spread","commission","slippage","financing"]
        for c in s["components"].values():
            assert c["disposition"] == "EXPLICITLY_STRESSED"
            if c["value"] == "0": assert c["zero_semantics"] == "EXPLICIT_SCENARIO_ASSUMPTION_NOT_EMPIRICAL_AUTHORITY"
def test_family_is_common_fixed_and_result_independent():
    d=_load()
    assert d["complete_frozen_generation3_family_covered"] is True
    assert d["scenario_order_frozen"] is True
    assert d["historical_outcomes_used"] is False
    assert d["scenario_selection_or_removal_after_results_allowed"] is False
def test_no_broker_claim_and_no_evaluation_authority():
    d=_load()
    assert d["broker_selected"] is False
    assert d["broker_specific_realism_claim"] is False
    assert d["scenario_family_frozen"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
