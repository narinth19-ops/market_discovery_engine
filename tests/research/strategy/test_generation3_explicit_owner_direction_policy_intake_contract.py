from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "89-generation-3-explicit-owner-direction-policy-intake-contract.json"
)

M88_IDENTITY = (
    "sha256:a7548923c0557e66efad96dc89effac952a781ce88600233627d67bf2a5e693d"
)

def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())

def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("explicit_owner_direction_policy_intake_contract_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def test_m89_exists():
    assert PATH.exists()

def test_identity_recomputes_exactly():
    d = _load()
    assert (
        d["explicit_owner_direction_policy_intake_contract_identity"]
        == _identity(d)
    )

def test_exact_m88_preflight_is_bound():
    d = _load()
    assert (
        d["source_explicit_owner_direction_policy_preflight_identity"]
        == M88_IDENTITY
    )

def test_owner_identity_is_required():
    d = _load()
    assert d["policy_owner_identity_required"] is True

def test_policy_provenance_is_required():
    d = _load()
    assert d["policy_provenance_required"] is True

def test_policy_effective_period_is_required():
    d = _load()
    assert d["policy_effective_date_or_validity_period_required"] is True

def test_direction_enum_is_exact():
    d = _load()
    assert d["allowed_direction_values"] == ["LONG", "SHORT"]
    assert d["exact_direction_declaration_required"] is True

def test_complete_frozen_generation3_family_is_required():
    d = _load()
    assert d["generation3_family_size"] == 11
    assert d["complete_frozen_generation3_family_coverage_required"] is True

def test_result_independence_is_required():
    d = _load()
    assert d["result_independence_required"] is True
    assert d["historical_performance_direction_selection_allowed"] is False

def test_generation1_direction_inheritance_is_prohibited():
    d = _load()
    assert d["generation1_direction_inheritance_allowed"] is False
    assert d["prior_generation_direction_may_substitute"] is False

def test_policy_identity_computation_is_required():
    d = _load()
    assert d["policy_identity_required"] is True
    assert (
        d["policy_identity_algorithm"]
        == "SHA256_CANONICAL_JSON_SORT_KEYS_COMPACT_SEPARATORS"
    )

def test_no_policy_is_supplied_by_m89():
    d = _load()
    assert d["owner_direction_policy_received"] is False
    assert d["owner_direction_policy_identity"] is None
    assert d["selected_direction"] is None

def test_execution_remains_fail_closed():
    d = _load()
    assert d["direction_dependent_execution_authorized"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["generation3_historical_result_count"] == 0

def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "EXPLICIT_OWNER_DIRECTION_POLICY_INTAKE_CONTRACT_FROZEN_POLICY_REQUIRED"
    )
