from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "88-generation-3-explicit-owner-direction-policy-preflight.json"
)

M87_IDENTITY = (
    "sha256:deabfc57d7afcb691e134074b2f65e567bfdca416a00f3cdd2c474abc008f507"
)

def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())

def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("explicit_owner_direction_policy_preflight_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def test_m88_exists():
    assert PATH.exists()

def test_identity_recomputes_exactly():
    d = _load()
    assert d["explicit_owner_direction_policy_preflight_identity"] == _identity(d)

def test_exact_m87_terminal_closure_is_bound():
    d = _load()
    assert (
        d["source_direction_authority_acquisition_terminal_closure_identity"]
        == M87_IDENTITY
    )

def test_authority_class_is_exact():
    d = _load()
    assert (
        d["direction_authority_class"]
        == "EXPLICIT_EX_ANTE_OWNER_DIRECTION_POLICY"
    )

def test_owner_identity_and_provenance_are_required():
    d = _load()
    assert d["policy_owner_identity_required"] is True
    assert d["policy_provenance_required"] is True

def test_effective_period_is_required():
    d = _load()
    assert d["policy_effective_date_or_validity_period_required"] is True

def test_exact_direction_declaration_is_required():
    d = _load()
    assert d["exact_direction_declaration_required"] is True
    assert d["allowed_direction_values"] == ["LONG", "SHORT"]

def test_complete_frozen_family_must_be_covered():
    d = _load()
    assert d["generation3_family_size"] == 11
    assert d["complete_frozen_generation3_family_coverage_required"] is True

def test_result_independence_is_required():
    d = _load()
    assert d["result_independence_required"] is True
    assert d["historical_performance_direction_selection_allowed"] is False

def test_policy_must_predate_historical_evaluation():
    d = _load()
    assert d["policy_must_predate_historical_evaluation"] is True
    assert d["pre_historical_evaluation_freeze_required"] is True

def test_no_policy_has_been_received():
    d = _load()
    assert d["owner_direction_policy_received"] is False
    assert d["owner_direction_policy_identity"] is None

def test_direction_remains_unresolved():
    d = _load()
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["economic_direction"] == "UNRESOLVED"

def test_runtime_and_outcomes_remain_fail_closed():
    d = _load()
    assert d["runtime_invocation_authorized"] is False
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_result_count"] == 0

def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "EXPLICIT_OWNER_DIRECTION_POLICY_PREFLIGHT_READY_POLICY_REQUIRED"
    )
