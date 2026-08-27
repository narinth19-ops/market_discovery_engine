from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "115-generation-3-corrected-direction-discovery-"
    "invocation-environment-contract.json"
)

M114 = (
    "sha256:beb48c255592f792b09cb6beea0551769b7e1779d209a3e37fcede74712c159e"
)

M112 = (
    "sha256:5ef0f0800c4ff7873f76b61ff711982050258fac1c0d41bd315b667798c678ae"
)


def _load() -> dict:
    assert ARTIFACT.exists(), ARTIFACT
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("corrected_invocation_environment_contract_identity")

    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_m115_exists_and_identity_recomputes() -> None:
    d = _load()
    assert (
        d["corrected_invocation_environment_contract_identity"]
        == _identity(d)
    )


def test_failure_closure_and_runtime_identity_lineage_are_bound() -> None:
    d = _load()
    assert d["source_m114_identity"] == M114
    assert d["source_m112_identity"] == M112


def test_repository_root_import_context_is_frozen() -> None:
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


def test_prior_bad_invocation_semantics_are_prohibited() -> None:
    d = _load()

    assert d["prohibited_pythonpath"] == "src"
    assert d["prior_failed_invocation_reusable"] is False
    assert d["source_m113_reusable"] is False


def test_scientific_runtime_is_unchanged() -> None:
    d = _load()

    assert d["runtime_implementation_modified"] is False
    assert d["scientific_protocol_modified"] is False
    assert d["production_inputs_modified"] is False

    assert d["horizon_source_bars"] == 10
    assert d["alternative_horizon_authorized"] is False


def test_environment_contract_does_not_authorize_execution() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is False
    assert d["fresh_one_shot_authorization_required"] is True


def test_outcomes_remain_uninspected() -> None:
    d = _load()

    assert d["forward_returns_materialized"] is False
    assert d["annual_effects_computed"] is False
    assert d["sign_flip_computed"] is False
    assert d["bh_computed"] is False
    assert d["direction_outcomes_inspected"] is False


def test_terminal_disposition() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "CORRECTED_DIRECTION_DISCOVERY_INVOCATION_ENVIRONMENT_FROZEN_FRESH_ONE_SHOT_AUTHORIZATION_REQUIRED"
    )
