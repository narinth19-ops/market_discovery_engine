import hashlib
import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "80-generation-3-runtime-authorization-consistency-readjudication.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M78 = (
    "sha256:71f86f0e6fbb585dfaaeb24a338bfa6e"
    "432f9b669978c694c87941580cb7bf52"
)

def _load():
    assert PATH.exists()
    return json.loads(PATH.read_text())

def _identity(d):
    x = dict(d)
    recorded = x.pop(
        "runtime_authorization_consistency_readjudication_identity"
    )
    raw = json.dumps(
        x,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    return recorded, "sha256:" + hashlib.sha256(raw).hexdigest()

def test_m80_exists():
    assert PATH.exists()

def test_identity_recomputes():
    recorded, observed = _identity(_load())
    assert recorded == observed

def test_exact_m78_is_superseded_for_actual_invocation():
    d = _load()
    assert d["source_m78_execution_authorization_identity"] == M78
    assert d["m78_historical_record_preserved"] is True
    assert d["m78_actual_invocation_authority_superseded"] is True

def test_direction_is_unresolved():
    d = _load()
    assert d["economic_direction_status"] == "UNRESOLVED"
    assert d["direction_dependent_execution_authorized"] is False

def test_direction_dependent_contract_is_incomplete():
    d = _load()
    assert d["executable_contract_complete"] is False
    assert d["unresolved_execution_fields"] == [
        "direction",
        "take_profit_atr_multiple",
        "stop_loss_atr_multiple",
        "direction_specific_gap_policy",
        "direction_specific_return_convention",
    ]

def test_runtime_invocation_is_fail_closed():
    d = _load()
    assert d["runtime_invocation_authorized"] is False
    assert d["actual_runtime_invocation_allowed"] is False

def test_no_generation1_execution_defaults_are_promoted():
    d = _load()
    assert d["generation1_execution_contract_authoritative"] is False
    assert d["generation1_execution_values_may_fill_gaps"] is False

def test_no_parameter_selection_is_performed():
    d = _load()
    assert d["direction_selected_by_this_artifact"] is False
    assert d["take_profit_selected_by_this_artifact"] is False
    assert d["stop_loss_selected_by_this_artifact"] is False

def test_historical_outcomes_remain_zero():
    d = _load()
    assert d["generation3_historical_result_count"] == 0
    assert d["generation3_historical_outcomes_evaluated"] is False
    assert not RESULT.exists()

def test_optimization_remains_prohibited():
    d = _load()
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"

def test_live_execution_remains_unauthorized():
    d = _load()
    assert d["live_execution_authorized"] is False
    assert d["broker_selection_authorized"] is False

def test_validation_is_fail_closed():
    d = _load()
    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_UNTIL_DIRECTION_DEPENDENT_EXECUTION_AUTHORITY_RESOLVED"
    )

def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "RUNTIME_AUTHORIZATION_INCOMPLETE_DIRECTION_DEPENDENT_EXECUTION_AUTHORITY_REQUIRED"
    )
