from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "93-generation-3-data-derived-direction-discovery-architecture-readjudication.json"
)

M92_IDENTITY = (
    "sha256:881e5ead34551a2aded1da0bcdf3279022aae7ad9f806629edf97c0e2a2977cb"
)

def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())

def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("data_derived_direction_discovery_architecture_readjudication_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def test_m93_exists():
    assert PATH.exists()

def test_identity_recomputes_exactly():
    d = _load()
    assert (
        d["data_derived_direction_discovery_architecture_readjudication_identity"]
        == _identity(d)
    )

def test_exact_m92_terminal_closure_is_bound():
    d = _load()
    assert (
        d["source_owner_direction_policy_submission_requirement_terminal_closure_identity"]
        == M92_IDENTITY
    )

def test_owner_selected_direction_is_not_primary_path():
    d = _load()
    assert d["owner_selected_direction_primary_research_path"] is False
    assert d["manual_direction_override_allowed"] is False

def test_direction_must_be_data_derived():
    d = _load()
    assert d["data_derived_direction_discovery_required"] is True
    assert d["direction_discovery_protocol_must_be_frozen_before_outcomes"] is True

def test_discovery_and_validation_data_must_be_separate():
    d = _load()
    assert d["direction_discovery_and_validation_data_separation_required"] is True
    assert d["untouched_validation_required_after_direction_discovery"] is True

def test_admissible_direction_outputs_are_exact():
    d = _load()
    assert d["admissible_direction_outputs"] == [
        "LONG",
        "SHORT",
        "UNRESOLVED",
    ]

def test_unresolved_is_valid():
    d = _load()
    assert d["unresolved_direction_is_valid_terminal_outcome"] is True

def test_direction_freeze_is_irreversible_for_validation():
    d = _load()
    assert d["direction_must_freeze_before_validation"] is True
    assert d["direction_change_after_validation_opened_allowed"] is False

def test_failed_validation_cannot_trigger_reverse_direction():
    d = _load()
    assert d["opposite_direction_retry_after_validation_failure_allowed"] is False

def test_profitability_optimization_is_prohibited():
    d = _load()
    assert d["historical_profitability_direction_optimization_allowed"] is False
    assert d["tp_sl_timeout_cost_optimization_allowed"] is False

def test_no_outcomes_are_inspected_by_m93():
    d = _load()
    assert d["direction_discovery_outcomes_inspected_by_this_artifact"] is False
    assert d["validation_outcomes_inspected_by_this_artifact"] is False

def test_no_direction_is_selected_by_m93():
    d = _load()
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["economic_direction"] == "UNRESOLVED"

def test_runtime_remains_blocked():
    d = _load()
    assert d["runtime_invocation_authorized"] is False
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_result_count"] == 0

def test_target_architecture_is_exact():
    d = _load()
    assert d["target_architecture"] == [
        "FROZEN_G3_HYPOTHESES",
        "FROZEN_DIRECTION_DISCOVERY_PROTOCOL",
        "DIRECTION_DISCOVERY_DATA",
        "LONG|SHORT|UNRESOLVED",
        "DIRECTION_FREEZE",
        "UNTOUCHED_VALIDATION",
        "PASS|FAIL",
    ]

def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "GENERATION3_DATA_DERIVED_DIRECTION_DISCOVERY_ARCHITECTURE_REQUIRED"
    )
