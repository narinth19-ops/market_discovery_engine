from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "92-generation-3-owner-direction-policy-submission-requirement-terminal-closure.json"
)

M91_IDENTITY = (
    "sha256:1d726d3364243309361918b23903815172de317883fbda6b65cfa8a220337d71"
)

def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())

def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("owner_direction_policy_submission_requirement_terminal_closure_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def test_m92_exists():
    assert PATH.exists()

def test_identity_recomputes_exactly():
    d = _load()
    assert (
        d["owner_direction_policy_submission_requirement_terminal_closure_identity"]
        == _identity(d)
    )

def test_exact_m91_is_bound():
    d = _load()
    assert (
        d["source_owner_direction_policy_submission_availability_adjudication_identity"]
        == M91_IDENTITY
    )

def test_owner_policy_submission_is_unmet_prerequisite():
    d = _load()
    assert d["verified_owner_direction_policy_submission_required"] is True
    assert d["verified_owner_direction_policy_submission_available"] is False

def test_repository_native_authority_path_is_closed():
    d = _load()
    assert d["further_repository_native_direction_authority_path_available"] is False
    assert d["synthetic_authority_path_creation_allowed"] is False

def test_exact_submission_contracts_are_required():
    d = _load()
    assert d["m89_intake_contract_binding_required"] is True
    assert d["m90_submission_intake_boundary_binding_required"] is True

def test_submission_fabrication_is_prohibited():
    d = _load()
    assert d["policy_submission_fabrication_allowed"] is False

def test_direction_cannot_resolve_without_verified_submission():
    d = _load()
    assert d["direction_resolution_requires_verified_submission"] is True
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["economic_direction"] == "UNRESOLVED"

def test_direction_dependent_execution_is_prohibited():
    d = _load()
    assert d["direction_dependent_execution_authorized"] is False

def test_runtime_remains_prohibited():
    d = _load()
    assert d["runtime_invocation_authorized"] is False

def test_historical_outcomes_remain_zero():
    d = _load()
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_result_count"] == 0

def test_result_independence_is_preserved():
    d = _load()
    assert d["result_independence_required"] is True
    assert d["historical_outcomes_may_create_direction_authority"] is False

def test_blocking_state_is_explicit():
    d = _load()
    assert d["generation3_progression_blocked"] is True
    assert d["blocking_prerequisite"] == "VERIFIED_OWNER_DIRECTION_POLICY_SUBMISSION"

def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "GENERATION3_BLOCKED_PENDING_VERIFIED_OWNER_DIRECTION_POLICY_SUBMISSION"
    )
