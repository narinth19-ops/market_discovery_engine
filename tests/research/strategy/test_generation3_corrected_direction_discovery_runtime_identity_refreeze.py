from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "112-generation-3-corrected-direction-discovery-runtime-identity-refreeze.json"
)

M110_IDENTITY = (
    "sha256:53c2f0a6749081410a3134441972fc5160bf0423c21920046353f8ca79a4ba86"
)

EXPECTED = {
    "src/research/strategy/generation3_direction_discovery_runtime.py":
        "sha256:357c0f567dd67b052eb43365d64836e41ca933357ef61e0d5bf751cd7127c5b4",
    "src/research/strategy/generation3_direction_discovery_execution.py":
        "sha256:cb7e031efe26a8b8dc5a5b99e4deadd153660beaec0357ab6a5026df14f95e51",
    "src/research/statistics/exact_paired_sign_flip.py":
        "sha256:32c452807ecd52217e0da8ef573fb0ae7c0d1a4fd1092ee0bbe945d46b5214cf",
    "src/research/statistics/benjamini_hochberg.py":
        "sha256:62b51cf19fcad1f87937777016f0eab8d63c1031833f618e900372b3629bf32f",
    "src/research/walk_forward/incremental.py":
        "sha256:9964f69b8db6172891ba9476e766967ed0253eef3be08d0ec7b16a5bc27180f8",
    "scripts/run_generation3_direction_discovery.py":
        "sha256:39b95ad52a21bb563858b1dcdcd7c090babbfbb0a40ab592abd53c8e19b5a03d",
}


def _load() -> dict:
    assert PATH.exists(), PATH
    return json.loads(PATH.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("corrected_runtime_identity_refreeze_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def test_m112_exists():
    assert PATH.exists()


def test_identity_recomputes():
    d = _load()
    assert d["corrected_runtime_identity_refreeze_identity"] == _identity(d)


def test_m110_is_bound():
    d = _load()
    assert d["source_m110_identity"] == M110_IDENTITY


def test_corrected_head_is_bound():
    d = _load()
    assert d["source_m111_head"] == (
        "f48504ad6dfbb8db9ffad58943533f663ee6efbb"
    )


def test_all_runtime_implementation_identities_are_exact():
    d = _load()
    assert d["runtime_implementation_identities"] == EXPECTED


def test_execution_identity_changed_from_m107():
    d = _load()
    assert (
        d["prior_execution_identity"]
        == "sha256:84534963daa1161f98987428b3fd8a7f317483ff13b608ca452b04b2f31774c0"
    )
    assert (
        d["corrected_execution_identity"]
        == "sha256:cb7e031efe26a8b8dc5a5b99e4deadd153660beaec0357ab6a5026df14f95e51"
    )
    assert (
        d["prior_execution_identity"]
        != d["corrected_execution_identity"]
    )


def test_m108_authorization_is_not_reusable():
    d = _load()
    assert d["prior_m108_authorization_reusable"] is False
    assert d["new_execution_authorization_required"] is True


def test_runtime_remains_closed():
    d = _load()
    assert d["runtime_invocation_authorized"] is False


def test_outcomes_remain_absent_and_uninspected():
    d = _load()
    assert d["direction_outcomes_inspected"] is False
    assert d["forward_returns_materialized"] is False
    assert d["annual_effects_computed"] is False
    assert d["sign_flip_computed"] is False
    assert d["bh_computed"] is False


def test_horizon_remains_immutable():
    d = _load()
    assert d["horizon_source_bars"] == 10
    assert d["alternative_horizon_tried"] is False


def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "CORRECTED_DIRECTION_DISCOVERY_RUNTIME_IDENTITIES_REFROZEN_NEW_EXECUTION_AUTHORIZATION_REQUIRED"
    )
