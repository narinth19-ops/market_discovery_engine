import hashlib, json
from pathlib import Path

PATH=Path("docs/strategy-research/generation-3/65-generation-3-timeout-owner-temporal-policy-decision-intake.json")
def _load():
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())
def test_m65_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d=_load(); c=d.pop("timeout_owner_temporal_policy_decision_intake_identity")
    assert c=="sha256:"+hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
def test_intake_binds_m63_and_m64():
    d=_load()
    assert d["source_timeout_owner_temporal_policy_authority_contract_identity"]=="sha256:d196d678c3a249c895118cec7428ab4b8d7ed15d23285dced38d8f132ad4b2c5"
    assert d["source_timeout_owner_temporal_policy_decision_handoff_identity"]=="sha256:6aa86c55eee9ce604df356342c7748e7145518f14e7c419609f0fefef0417979"
def test_exact_owner_value_and_authority_are_intaked():
    d=_load()["owner_decision"]
    assert d["policy_owner_identity"]=="MARKET_DISCOVERY_ENGINE_RESEARCH_OWNER"
    assert d["policy_source_identity"]=="GENERATION3_EXPLICIT_EX_ANTE_OWNER_TEMPORAL_POLICY_V1"
    assert d["governed_execution_field"]=="timeout_maximum_holding_horizon"
    assert d["timeout_unit"]=="bars"
    assert d["timeout_maximum_holding_horizon_or_deterministic_formula"]=="10"
    assert d["complete_family_applicability_declaration"] is True
    assert d["result_independence_declaration"] is True
    assert d["pre_evaluation_freeze_declaration"] is True
def test_temporal_semantics_are_all_supplied():
    d=_load()["owner_decision"]
    for k in ["timeout_clock_start_semantics","timeout_exit_trigger_semantics","barrier_vs_timeout_precedence","exact_timestamp_or_bar_tie_handling","generation3_execution_mapping"]: assert d[k]
def test_generation1_numeric_equality_is_authority_independent():
    d=_load()
    assert d["generation1_10_bars_authority_status"]=="NON_AUTHORITATIVE_FOR_GENERATION3"
    assert d["numeric_equality_disposition"]=="NUMERICALLY_EQUAL_BUT_AUTHORITY_INDEPENDENT"
    assert d["generation1_value_used_as_authority"] is False
def test_intake_waits_for_validation_and_freeze():
    d=_load()
    assert d["intake_status"]=="RECEIVED_PENDING_VALIDATION_AND_IDENTITY_FREEZE"
    assert d["owner_policy_validated"] is False
    assert d["timeout_value_selected"] is False
    assert d["timeout_value_frozen"] is False
    assert d["timeout_maximum_holding_horizon_resolved"] is False
def test_intake_remains_fail_closed():
    d=_load()
    assert d["generation3_historical_evaluation"]=="NOT_AUTHORIZED"
    assert d["generation3_optimization"]=="NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"]=="FAIL_CLOSED"
