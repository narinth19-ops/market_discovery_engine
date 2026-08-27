import hashlib
import json
from pathlib import Path


PATH = Path("docs/strategy-research/generation-3/53-generation-3-position-sizing-resolution-closure.json")
M52 = "sha256:4993905397443782607ea41cd81635ef1d32cc92c68721e9d3b3e60bb79281cf"


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_resolution_closure_exists() -> None:
    assert PATH.exists()


def test_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("position_sizing_resolution_closure_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_closure_binds_frozen_owner_authority() -> None:
    d = _load()
    assert d["source_owner_capital_policy_authority_freeze_identity"] == M52
    assert d["selected_authority_class"] == "EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY"
    assert d["selected_authority_identity"] == M52
    assert d["policy_source_identity"] == "GENERATION3_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY_V1"


def test_position_sizing_is_legitimately_resolved() -> None:
    d = _load()
    assert d["execution_field"] == "position_sizing_magnitude"
    assert d["selected_position_sizing_magnitude"] == "0.001"
    assert d["generation3_execution_mapping"] == "target_risk_fraction = Decimal('0.001') for every strategy in the complete frozen Generation-3 family"
    assert d["position_sizing_value_selected"] is True
    assert d["position_sizing_value_frozen"] is True
    assert d["position_sizing_magnitude_resolved"] is True
    assert d["resolution_status"] == "RESOLVED_BY_FROZEN_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY"


def test_no_generation2_authority_substitution_occurred() -> None:
    d = _load()
    assert d["generation2_target_risk_fraction_reference"] == "0.001"
    assert d["generation2_target_risk_fraction_authoritative_for_g3"] is False
    assert d["generation2_authority_substitution_occurred"] is False
    assert d["numeric_match_is_authority_evidence"] is False


def test_exact_two_out_of_scope_blockers_remain() -> None:
    d = _load()
    assert d["remaining_unresolved_execution_fields"] == [
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 2
    assert d["timeout_maximum_holding_horizon_resolved_by_this_closure"] is False
    assert d["cost_accounting_transaction_cost_authority_resolved_by_this_closure"] is False


def test_resolution_remains_fail_closed_for_execution_and_evaluation() -> None:
    d = _load()
    assert d["all_execution_fields_resolved"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["execution_assignment_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"


def test_sensitivity_experiment_remains_separate() -> None:
    d = _load()
    assert d["primary_position_sizing_magnitude"] == "0.001"
    assert d["future_sensitivity_experiment_authorized"] is False
    assert d["future_sensitivity_requires_separate_preregistration"] is True
    assert d["future_sensitivity_results_may_redefine_primary_value"] is False
