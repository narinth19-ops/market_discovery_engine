import hashlib
import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "81-generation-3-direction-authority-resolution-preflight.json"
)

REGISTRY_IDENTITY = (
    "sha256:17c97d579a9893cc5de86a073fd93d24dcd0dbc6150b9acbf14b3adb5be5721a"
)

M80_IDENTITY = (
    "sha256:320b3f88181192a1275f702c9593ab30c2b5d883de69675ba826de131a1c71ca"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _canonical_identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("direction_authority_resolution_preflight_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def test_m81_exists():
    assert PATH.exists()


def test_identity_recomputes_exactly():
    d = _load()
    assert (
        d["direction_authority_resolution_preflight_identity"]
        == _canonical_identity(d)
    )


def test_exact_m80_is_bound():
    d = _load()
    assert (
        d["source_runtime_authorization_consistency_readjudication_identity"]
        == M80_IDENTITY
    )


def test_exact_frozen_generation3_family_is_bound():
    d = _load()
    assert d["generation3_family_identity"] == REGISTRY_IDENTITY
    assert d["generation3_family_size"] == 11
    assert d["complete_frozen_generation3_family_required"] is True


def test_direction_remains_unresolved():
    d = _load()
    assert d["economic_direction_status"] == "UNRESOLVED"
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None


def test_no_historical_result_direction_selection():
    d = _load()
    assert d["historical_performance_direction_selection_allowed"] is False
    assert d["result_dependent_direction_selection_allowed"] is False


def test_generation1_direction_is_not_authority():
    d = _load()
    assert d["generation1_direction_inheritance_allowed"] is False
    assert d["generation1_direction_authoritative_for_generation3"] is False


def test_admissible_authority_classes_are_explicit():
    d = _load()

    assert d["admissible_direction_authority_classes"] == [
        "GENERATION3_NATIVE_MECHANISTIC_DIRECTION_AUTHORITY",
        "GENERATION3_EXTERNAL_DIRECTION_AUTHORITY",
        "GENERATION3_EXPLICIT_EX_ANTE_OWNER_DIRECTION_POLICY",
    ]


def test_repository_native_direction_authority_not_promoted():
    d = _load()
    assert d["repository_native_direction_authority_available"] is False
    assert d["existing_generation3_direction_authority_available"] is False


def test_direction_dependent_execution_remains_blocked():
    d = _load()
    assert d["direction_dependent_execution_authorized"] is False
    assert d["runtime_invocation_authorized"] is False


def test_tp_sl_resolution_remains_out_of_scope():
    d = _load()
    assert d["take_profit_resolution_by_this_artifact"] is False
    assert d["stop_loss_resolution_by_this_artifact"] is False


def test_no_historical_outcomes():
    d = _load()
    assert d["generation3_historical_outcomes_evaluated"] is False
    assert d["generation3_historical_result_count"] == 0


def test_validation_remains_fail_closed():
    d = _load()
    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_DIRECTION_AUTHORITY_REQUIRED"
    )


def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "DIRECTION_AUTHORITY_RESOLUTION_PREFLIGHT_COMPLETE"
    )
