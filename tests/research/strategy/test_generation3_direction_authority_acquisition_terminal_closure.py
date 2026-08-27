from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "87-generation-3-direction-authority-acquisition-terminal-closure.json"
)

M86_IDENTITY = (
    "sha256:e1181fd90ba378f189636a725fc44fefe9fd484374e479ba0479f3bcae5fc4bc"
)

def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())

def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("direction_authority_acquisition_terminal_closure_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def test_m87_exists():
    assert PATH.exists()

def test_identity_recomputes_exactly():
    d = _load()
    assert (
        d["direction_authority_acquisition_terminal_closure_identity"]
        == _identity(d)
    )

def test_exact_m86_is_bound():
    d = _load()
    assert (
        d["source_direction_authority_intake_availability_adjudication_identity"]
        == M86_IDENTITY
    )

def test_current_acquisition_path_is_exhausted():
    d = _load()
    assert d["repository_native_direction_authority_available"] is False
    assert d["current_direction_authority_acquisition_path_exhausted"] is True

def test_future_admissible_authority_classes_remain_explicit():
    d = _load()
    assert d["admissible_future_direction_authority_classes"] == [
        "EXPLICIT_EX_ANTE_OWNER_DIRECTION_POLICY",
        "EXTERNAL_DOMAIN_DIRECTION_AUTHORITY",
        "GENERATION3_NATIVE_MECHANISTIC_DIRECTION_AUTHORITY",
    ]

def test_external_owner_or_mechanistic_authority_is_required():
    d = _load()
    assert d["new_admissible_direction_authority_required"] is True

def test_result_independence_is_preserved():
    d = _load()
    assert d["result_independence_required"] is True
    assert d["historical_outcomes_may_create_direction_authority"] is False

def test_authority_must_predate_historical_evaluation():
    d = _load()
    assert d["authority_must_predate_historical_evaluation"] is True

def test_complete_generation3_family_must_be_covered():
    d = _load()
    assert d["generation3_family_size"] == 11
    assert d["complete_frozen_generation3_family_coverage_required"] is True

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
        == "DIRECTION_AUTHORITY_ACQUISITION_TERMINALLY_FAIL_CLOSED_EXTERNAL_OR_OWNER_AUTHORITY_REQUIRED"
    )
