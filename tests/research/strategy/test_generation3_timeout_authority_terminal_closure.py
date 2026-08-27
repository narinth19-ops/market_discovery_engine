import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "57-generation-3-timeout-authority-terminal-closure.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_m57_exists() -> None:
    assert PATH.exists()


def test_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("timeout_authority_terminal_closure_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_closure_binds_exact_current_timeout_chain() -> None:
    d = _load()
    assert d["source_timeout_authority_preflight_identity"] == "sha256:e8fd85ca7fa690ddec964cd3ca716a3fdf69062a44f67ae5af951b4e887da70c"
    assert d["source_timeout_authority_acquisition_contract_identity"] == "sha256:46ca4fed4572ba69f0b58fd81e8e0b73020eaa973352f65066045d628ea255de"
    assert d["source_timeout_authority_availability_adjudication_identity"] == "sha256:d5e037453bcedb4e868625882e7ef3d73e4e31798fe45bd17e81ca1131e03ef1"
    assert d["source_timeout_owner_temporal_policy_decision_preflight_identity"] == "sha256:1c9c8daaf26442ce337c9c7515831b7099f23cc937f030ed9268655f0f7de8fb"


def test_position_sizing_resolution_is_bound_and_immutable() -> None:
    d = _load()
    assert d["source_position_sizing_resolution_closure_identity"] == "sha256:bb4f5cc7735e78e93d99481e74a07135712c0decb52bbd123d4f979ffd91c271"
    assert d["position_sizing_magnitude"] == "0.001"
    assert d["position_sizing_authority"] == "GENERATION3_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY_V1"
    assert d["position_sizing_selected"] is True
    assert d["position_sizing_frozen"] is True


def test_terminal_disposition_is_exact_and_no_value_is_invented() -> None:
    d = _load()
    assert d["execution_field"] == "timeout_maximum_holding_horizon"
    assert d["required_authority_class"] == "GENERATION3_NATIVE_MECHANISTIC_OR_EXTERNAL_TEMPORAL_POLICY"
    assert d["terminal_disposition"] == "FAIL_CLOSED_EXTERNAL_OR_OWNER_AUTHORITY_REQUIRED"
    assert d["selected_timeout_authority_class"] is None
    assert d["selected_timeout_authority_identity"] is None
    assert d["selected_timeout_maximum_holding_horizon"] is None
    assert d["timeout_value_selected"] is False
    assert d["timeout_value_frozen"] is False
    assert d["timeout_maximum_holding_horizon_resolved"] is False


def test_no_prohibited_source_created_timeout_authority() -> None:
    d = _load()
    assert d["generation1_10_source_bars_authoritative"] is False
    assert d["prior_generation_timeout_inherited"] is False
    assert d["implementation_default_used"] is False
    assert d["historical_profitability_inspected"] is False
    assert d["parameter_search_used"] is False
    assert d["historical_metric_conditioned_selection_used"] is False


def test_future_authority_requirements_remain_frozen() -> None:
    d = _load()
    assert d["admissible_future_authority_classes"] == [
        "GENERATION3_NATIVE_MECHANISTIC_TEMPORAL_POLICY",
        "EXPLICIT_EX_ANTE_OWNER_TEMPORAL_POLICY",
        "EXTERNAL_TEMPORAL_POLICY",
    ]
    assert d["future_authority_result_independence_required"] is True
    assert d["future_authority_pre_evaluation_freeze_required"] is True
    assert d["future_authority_immutable_identity_required"] is True


def test_exact_two_execution_blockers_remain() -> None:
    d = _load()
    assert d["remaining_unresolved_execution_fields"] == [
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 2
    assert d["transaction_cost_authority_resolved_by_this_closure"] is False


def test_execution_and_evaluation_remain_fail_closed() -> None:
    d = _load()
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
