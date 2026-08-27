from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "90-generation-3-owner-direction-policy-submission-intake-boundary.json"
)

M89_IDENTITY = (
    "sha256:26c4564b0da288865a721343dcc58348f6a300c565f07f0bff25d99c52345443"
)

def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())

def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("owner_direction_policy_submission_intake_boundary_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def test_m90_exists():
    assert PATH.exists()

def test_identity_recomputes_exactly():
    d = _load()
    assert (
        d["owner_direction_policy_submission_intake_boundary_identity"]
        == _identity(d)
    )

def test_exact_m89_contract_is_bound():
    d = _load()
    assert (
        d["source_explicit_owner_direction_policy_intake_contract_identity"]
        == M89_IDENTITY
    )

def test_submission_payload_fields_are_required():
    d = _load()
    assert d["required_submission_fields"] == [
        "policy_owner_identity",
        "policy_provenance",
        "policy_effective_date_or_validity_period",
        "declared_direction",
        "generation3_family_identity",
        "result_independence_declaration",
    ]

def test_owner_identity_verification_is_required():
    d = _load()
    assert d["policy_owner_identity_verification_required"] is True

def test_provenance_verification_is_required():
    d = _load()
    assert d["policy_provenance_verification_required"] is True

def test_effective_period_verification_is_required():
    d = _load()
    assert d["policy_effective_period_verification_required"] is True

def test_direction_validation_is_exact():
    d = _load()
    assert d["allowed_direction_values"] == ["LONG", "SHORT"]
    assert d["exact_direction_validation_required"] is True

def test_complete_frozen_family_binding_is_required():
    d = _load()
    assert d["generation3_family_size"] == 11
    assert d["complete_frozen_generation3_family_binding_required"] is True

def test_policy_identity_verification_is_required():
    d = _load()
    assert d["canonical_policy_identity_verification_required"] is True
    assert (
        d["policy_identity_algorithm"]
        == "SHA256_CANONICAL_JSON_SORT_KEYS_COMPACT_SEPARATORS"
    )

def test_result_independence_is_required():
    d = _load()
    assert d["result_independence_verification_required"] is True
    assert d["historical_derived_direction_allowed"] is False

def test_submission_is_still_absent():
    d = _load()
    assert d["policy_submission_received"] is False
    assert d["policy_submission_verified"] is False
    assert d["policy_submission_identity"] is None

def test_direction_and_runtime_remain_fail_closed():
    d = _load()
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["direction_dependent_execution_authorized"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["generation3_historical_result_count"] == 0

def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "OWNER_DIRECTION_POLICY_SUBMISSION_INTAKE_READY_SUBMISSION_REQUIRED"
    )
