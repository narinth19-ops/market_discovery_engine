from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "91-generation-3-owner-direction-policy-submission-availability-adjudication.json"
)

M90_IDENTITY = (
    "sha256:fcafcd5aa9fe8636820f004dfbc6d5d2eeeca64d6cfba87e9bc836bae72848d3"
)

def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())

def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("owner_direction_policy_submission_availability_adjudication_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def test_m91_exists():
    assert PATH.exists()

def test_identity_recomputes_exactly():
    d = _load()
    assert (
        d["owner_direction_policy_submission_availability_adjudication_identity"]
        == _identity(d)
    )

def test_exact_m90_boundary_is_bound():
    d = _load()
    assert (
        d["source_owner_direction_policy_submission_intake_boundary_identity"]
        == M90_IDENTITY
    )

def test_policy_submission_is_not_available():
    d = _load()
    assert d["owner_direction_policy_submission_available"] is False
    assert d["policy_submission_received"] is False

def test_submission_verification_cannot_begin():
    d = _load()
    assert d["policy_submission_verification_eligible"] is False
    assert d["policy_submission_verified"] is False

def test_policy_identity_is_absent():
    d = _load()
    assert d["policy_submission_identity"] is None

def test_owner_evidence_is_absent():
    d = _load()
    assert d["policy_owner_identity_available"] is False
    assert d["policy_provenance_available"] is False
    assert d["policy_validity_evidence_available"] is False

def test_family_binding_is_not_established():
    d = _load()
    assert d["complete_frozen_generation3_family_binding_established"] is False

def test_result_independence_evidence_is_not_established():
    d = _load()
    assert d["result_independence_evidence_available"] is False
    assert d["historical_derived_direction_allowed"] is False

def test_submission_cannot_be_fabricated():
    d = _load()
    assert d["submission_fabrication_allowed"] is False
    assert d["owner_evidence_fabrication_allowed"] is False

def test_direction_remains_unresolved():
    d = _load()
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["economic_direction"] == "UNRESOLVED"

def test_direction_dependent_execution_remains_blocked():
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
        == "OWNER_DIRECTION_POLICY_SUBMISSION_NOT_AVAILABLE_FAIL_CLOSED"
    )
