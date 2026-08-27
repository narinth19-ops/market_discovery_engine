from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "116-generation-3-fresh-corrected-direction-discovery-"
    "production-authorization.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "direction_discovery_result.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M112 = (
    "sha256:5ef0f0800c4ff7873f76b61ff711982050258fac1c0d41bd315b667798c678ae"
)

M114 = (
    "sha256:beb48c255592f792b09cb6beea0551769b7e1779d209a3e37fcede74712c159e"
)

M115 = (
    "sha256:4a8b557c4d249134e6e201887b181a312424fd73d951c695d075828ab5e82b76"
)


def _load() -> dict:
    assert ARTIFACT.exists(), ARTIFACT
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("fresh_production_authorization_identity")

    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _sha(path: str) -> str:
    return (
        "sha256:"
        + hashlib.sha256(Path(path).read_bytes()).hexdigest()
    )


def test_m116_exists_and_identity_recomputes() -> None:
    d = _load()
    assert d["fresh_production_authorization_identity"] == _identity(d)


def test_lineage_binds_corrected_runtime_and_failure_closure() -> None:
    d = _load()

    assert d["source_m112_identity"] == M112
    assert d["source_m114_identity"] == M114
    assert d["source_m115_identity"] == M115

    assert d["source_m113_reusable"] is False


def test_corrected_invocation_environment_is_exact() -> None:
    d = _load()

    assert d["working_directory"] == (
        "/Users/narinthongyoo/market_discovery_engine"
    )
    assert d["pythonpath"] == "."
    assert d["repository_root_import_visible"] is True

    assert d["invocation_form"] == (
        "PYTHONPATH=. python "
        "scripts/run_generation3_direction_discovery.py <authorization>"
    )


def test_runtime_implementation_bindings_are_exact() -> None:
    d = _load()

    assert d["runtime_implementation_identities"] == {
        "runtime":
            "sha256:357c0f567dd67b052eb43365d64836e41ca933357ef61e0d5bf751cd7127c5b4",
        "execution":
            "sha256:cb7e031efe26a8b8dc5a5b99e4deadd153660beaec0357ab6a5026df14f95e51",
        "sign_flip":
            "sha256:32c452807ecd52217e0da8ef573fb0ae7c0d1a4fd1092ee0bbe945d46b5214cf",
        "bh":
            "sha256:62b51cf19fcad1f87937777016f0eab8d63c1031833f618e900372b3629bf32f",
    }


def test_all_production_inputs_remain_identity_bound() -> None:
    d = _load()

    assert len(d["production_input_bindings"]) == 22

    for binding in d["production_input_bindings"]:
        assert _sha(binding["path"]) == binding["sha256"]


def test_one_shot_scope_is_fresh_and_exact() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is True
    assert d["authorization_cardinality"] == (
        "EXACTLY_ONE_PRODUCTION_INVOCATION"
    )
    assert d["fresh_authorization"] is True
    assert d["prior_failed_authorization_consumed"] is True

    assert d["canonical_result_destination"] == str(RESULT)
    assert d["fail_if_destination_exists"] is True


def test_scientific_freeze_is_unchanged() -> None:
    d = _load()

    assert d["horizon_source_bars"] == 10
    assert d["alternative_horizon_authorized"] is False

    assert d["scientific_protocol_modified"] is False
    assert d["runtime_implementation_modified"] is False
    assert d["production_inputs_modified"] is False


def test_preexecution_blindness_is_preserved() -> None:
    d = _load()

    assert d["forward_returns_materialized"] is False
    assert d["annual_effects_computed"] is False
    assert d["sign_flip_computed"] is False
    assert d["bh_computed"] is False
    assert d["direction_outcomes_inspected"] is False

    # M116 records pre-execution blindness in the authorization artifact.
    # After its authorized one-shot is consumed, RESULT may legitimately exist.
    assert not HISTORICAL.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "FRESH_CORRECTED_DIRECTION_DISCOVERY_PRODUCTION_EXECUTION_AUTHORIZED_EXACTLY_ONE_INVOCATION_OUTCOMES_NOT_YET_INSPECTED"
    )
