from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "85-generation-3-direction-authority-decision-intake.json"
)

M84_IDENTITY = (
    "sha256:933053b34246abb5ba4ce7ad858d8ac9ed0a8e4e8d2b05ca6e9dbd42e57d22e8"
)
FAMILY_IDENTITY = (
    "sha256:17c97d579a9893cc5de86a073fd93d24dcd0dbc6150b9acbf14b3adb5be5721a"
)

def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())

def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("direction_authority_decision_intake_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def test_m85_exists():
    assert PATH.exists()

def test_identity_recomputes_exactly():
    d = _load()
    assert d["direction_authority_decision_intake_identity"] == _identity(d)

def test_exact_m84_handoff_is_bound():
    d = _load()
    assert d["source_direction_authority_decision_handoff_identity"] == M84_IDENTITY

def test_complete_frozen_family_is_bound():
    d = _load()
    assert d["generation3_family_identity"] == FAMILY_IDENTITY
    assert d["generation3_family_size"] == 11
    assert d["complete_frozen_generation3_family_required"] is True

def test_intake_requires_authority_payload():
    d = _load()
    assert d["authority_class_required"] is True
    assert d["authority_identity_required"] is True
    assert d["authority_provenance_required"] is True
    assert d["authority_effective_date_or_validity_period_required"] is True

def test_intake_has_not_received_admissible_authority():
    d = _load()
    assert d["direction_authority_decision_received"] is False
    assert d["selected_direction_authority_class"] is None
    assert d["selected_direction_authority_identity"] is None

def test_result_independence_is_required():
    d = _load()
    assert d["result_independence_required"] is True
    assert d["historical_outcomes_may_create_direction_authority"] is False
    assert d["historical_performance_direction_selection_allowed"] is False

def test_pre_evaluation_freeze_is_required():
    d = _load()
    assert d["authority_must_predate_historical_evaluation"] is True
    assert d["pre_historical_evaluation_freeze_required"] is True

def test_generation1_direction_cannot_be_inherited():
    d = _load()
    assert d["generation1_direction_inheritance_allowed"] is False
    assert d["prior_generation_direction_may_substitute"] is False

def test_direction_remains_unresolved():
    d = _load()
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["economic_direction"] == "UNRESOLVED"

def test_direction_dependent_execution_remains_blocked():
    d = _load()
    assert d["direction_dependent_execution_authorized"] is False
    assert d["runtime_invocation_authorized"] is False

def test_no_historical_outcomes_are_created():
    d = _load()
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_result_count"] == 0

def test_validation_remains_fail_closed():
    d = _load()
    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_PENDING_ADMISSIBLE_DIRECTION_AUTHORITY_INTAKE"
    )

def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "DIRECTION_AUTHORITY_DECISION_INTAKE_PENDING_ADMISSIBLE_AUTHORITY"
    )
