import hashlib, json
from pathlib import Path

PATH=Path("docs/strategy-research/generation-3/66-generation-3-timeout-owner-temporal-policy-authority-freeze.json")
def _load():
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())
def test_m66_exists(): assert PATH.exists()
def test_identity_is_canonical():
    d=_load(); c=d.pop("timeout_owner_temporal_policy_authority_freeze_identity")
    assert c=="sha256:"+hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
def test_intake_and_same_bar_authority_are_bound():
    d=_load()
    assert d["source_timeout_owner_temporal_policy_decision_intake_identity"]=="sha256:4e3818695843944c4ad509c500c3c7496d333f27ccaacaf838d5d21f84720bf9"
    assert d["source_same_bar_structural_value_freeze_identity"]=="sha256:5fa68a8b4532f007354f724780fd67764be727500df0aec8d81748b4f6d430e8"
def test_policy_identity_value_and_unit_are_frozen():
    d=_load()
    assert d["authority_class"]=="GENERATION3_EXPLICIT_EX_ANTE_OWNER_TEMPORAL_POLICY"
    assert d["policy_source_identity"]=="GENERATION3_EXPLICIT_EX_ANTE_OWNER_TEMPORAL_POLICY_V1"
    assert d["timeout_unit"]=="bars"
    assert d["timeout_maximum_holding_horizon"]==10
    assert d["timeout_value_selected"] is True and d["timeout_value_frozen"] is True
def test_clock_and_exit_mapping_are_deterministic():
    d=_load()
    assert d["entry_bar_holding_index"]==0
    assert d["timeout_trigger_rule"]=="canonical_source_bar_index - executed_entry_bar_index == 10"
    assert d["timeout_exit_price_semantics"]=="FROZEN_TIMEOUT_BAR_EXECUTABLE_CLOSE"
def test_barrier_and_tie_semantics_are_fail_closed():
    d=_load()
    assert d["barrier_before_timeout_precedence"]=="EARLIER_CANONICAL_SOURCE_BAR_BARRIER_EXITS_FIRST"
    assert d["timeout_bar_barrier_tie_handling"]=="EXCLUDE_EXPLICITLY_AMBIGUOUS_INTRABAR_ORDERING_NO_SYNTHETIC_PRECEDENCE"
    assert d["timeout_bar_no_barrier_handling"]=="EXIT_AT_FROZEN_TIMEOUT_BAR_EXECUTABLE_CLOSE"
def test_complete_family_and_result_independence_are_validated():
    d=_load()
    assert d["complete_frozen_generation3_family_covered"] is True
    assert d["historical_outcomes_used"] is False
    assert d["parameter_search_used"] is False
    assert d["pre_evaluation_freeze_validated"] is True
def test_generation1_equality_is_independent():
    d=_load()
    assert d["generation1_10_bars_authority_status"]=="NON_AUTHORITATIVE_FOR_GENERATION3"
    assert d["numeric_equality_disposition"]=="NUMERICALLY_EQUAL_BUT_AUTHORITY_INDEPENDENT"
    assert d["generation1_value_used_as_authority"] is False
def test_freeze_requires_separate_resolution_closure():
    d=_load()
    assert d["authority_validation_status"]=="VALID"
    assert d["timeout_maximum_holding_horizon_resolved"] is False
    assert d["resolution_closure_required"] is True
def test_freeze_does_not_authorize_results_or_execution():
    d=_load()
    assert d["generation3_historical_evaluation"]=="NOT_AUTHORIZED"
    assert d["generation3_optimization"]=="NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"]=="FAIL_CLOSED"
