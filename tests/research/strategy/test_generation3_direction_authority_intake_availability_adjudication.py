from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "86-generation-3-direction-authority-intake-availability-adjudication.json"
)

M85_IDENTITY = (
    "sha256:32f67aae4362bb1bd64bf66280768d99ede108d9658417b20e4ddf3fc1757493"
)

def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())

def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("direction_authority_intake_availability_adjudication_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def test_m86_exists():
    assert PATH.exists()

def test_identity_recomputes_exactly():
    d = _load()
    assert (
        d["direction_authority_intake_availability_adjudication_identity"]
        == _identity(d)
    )

def test_exact_m85_intake_is_bound():
    d = _load()
    assert d["source_direction_authority_decision_intake_identity"] == M85_IDENTITY

def test_no_authority_payload_is_available():
    d = _load()
    assert d["direction_authority_payload_available"] is False
    assert d["admissible_direction_authority_available"] is False

def test_no_authority_class_is_selected():
    d = _load()
    assert d["selected_direction_authority_class"] is None
    assert d["selected_direction_authority_identity"] is None

def test_authority_completeness_is_not_satisfied():
    d = _load()
    assert d["authority_identity_complete"] is False
    assert d["authority_provenance_complete"] is False
    assert d["authority_validity_period_complete"] is False

def test_complete_family_applicability_is_not_established():
    d = _load()
    assert d["complete_generation3_family_applicability_established"] is False

def test_result_independence_remains_required():
    d = _load()
    assert d["result_independence_required"] is True
    assert d["historical_outcomes_may_create_direction_authority"] is False

def test_pre_evaluation_freeze_is_not_eligible():
    d = _load()
    assert d["pre_historical_evaluation_freeze_eligible"] is False

def test_generation1_direction_cannot_substitute():
    d = _load()
    assert d["generation1_direction_inheritance_allowed"] is False
    assert d["prior_generation_direction_may_substitute"] is False

def test_direction_remains_unresolved():
    d = _load()
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["economic_direction"] == "UNRESOLVED"

def test_runtime_remains_fail_closed():
    d = _load()
    assert d["direction_dependent_execution_authorized"] is False
    assert d["runtime_invocation_authorized"] is False

def test_historical_outcomes_remain_zero():
    d = _load()
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_result_count"] == 0

def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "DIRECTION_AUTHORITY_INTAKE_NOT_AVAILABLE_FAIL_CLOSED"
    )
