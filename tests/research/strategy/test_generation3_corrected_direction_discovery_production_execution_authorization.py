from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "113-generation-3-corrected-direction-discovery-production-execution-authorization.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "direction_discovery_result.json"
)

HISTORICAL_RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M112_IDENTITY = (
    "sha256:5ef0f0800c4ff7873f76b61ff711982050258fac1c0d41bd315b667798c678ae"
)

M110_IDENTITY = (
    "sha256:53c2f0a6749081410a3134441972fc5160bf0423c21920046353f8ca79a4ba86"
)

EXPECTED_RUNTIME_IDENTITIES = {
    "runtime":
        "sha256:357c0f567dd67b052eb43365d64836e41ca933357ef61e0d5bf751cd7127c5b4",
    "execution":
        "sha256:cb7e031efe26a8b8dc5a5b99e4deadd153660beaec0357ab6a5026df14f95e51",
    "sign_flip":
        "sha256:32c452807ecd52217e0da8ef573fb0ae7c0d1a4fd1092ee0bbe945d46b5214cf",
    "bh":
        "sha256:62b51cf19fcad1f87937777016f0eab8d63c1031833f618e900372b3629bf32f",
}


def _load() -> dict:
    assert ARTIFACT.exists(), ARTIFACT
    return json.loads(ARTIFACT.read_text())


def _sha(path: str) -> str:
    return "sha256:" + hashlib.sha256(
        Path(path).read_bytes()
    ).hexdigest()


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop(
        "corrected_production_execution_authorization_identity"
    )

    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_m113_exists_and_identity_recomputes() -> None:
    d = _load()

    assert (
        d["corrected_production_execution_authorization_identity"]
        == _identity(d)
    )


def test_corrected_authority_lineage_is_exact() -> None:
    d = _load()

    assert d["source_m112_identity"] == M112_IDENTITY
    assert d["source_m110_identity"] == M110_IDENTITY
    assert d["prior_m108_authorization_reusable"] is False


def test_runtime_implementation_bindings_are_corrected() -> None:
    d = _load()

    assert (
        d["runtime_implementation_identities"]
        == EXPECTED_RUNTIME_IDENTITIES
    )


def test_all_production_inputs_are_identity_bound() -> None:
    d = _load()

    bindings = d["production_input_bindings"]

    assert len(bindings) == 22

    for binding in bindings:
        assert _sha(binding["path"]) == binding["sha256"]


def test_protocol_bindings_remain_frozen() -> None:
    d = _load()

    assert d["protocol_identities"] == {
        "m95":
            "sha256:11626f76ba05eb2510c03de767da0bc93f5fa5255f70c95771ad13da3538f3db",
        "m97":
            "sha256:c2e5ddf97defb566fcbce6f5dbfb0da1d3b6b6f5cb99b73bb690c85ef658e337",
        "m103":
            "sha256:5450e8301ea89e17489a4e513418be2bf23ce7270f79148b6f76c3413cb3f34f",
        "m105":
            "sha256:bf886ec62d3ba322833a2c6c824dde6dc918c24479996a21a6d06ebce5fc0633",
        "m106":
            "sha256:498beab5e60a2efd154b6cb9633389592d0b42e5cd61fe2849a86c560ac00b9c",
    }


def test_one_shot_scope_is_exact() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is True
    assert (
        d["authorization_cardinality"]
        == "EXACTLY_ONE_PRODUCTION_INVOCATION"
    )

    assert d["canonical_result_destination"] == str(RESULT)
    assert d["fail_if_destination_exists"] is True


def test_horizon_and_duplicate_authority_remain_frozen() -> None:
    d = _load()

    assert d["horizon_source_bars"] == 10

    assert (
        d["raw_price_duplicate_rule"]
        == "SAME_TIMESTAMP_AND_EXACT_IDENTICAL_OHLCV_COLLAPSE_TO_ONE_CANONICAL_SOURCE_BAR"
    )

    assert (
        d["conflicting_duplicate_rule"]
        == "SAME_TIMESTAMP_AND_CONFLICTING_OHLCV_FAIL_CLOSED"
    )

    assert d["alternative_horizon_authorized"] is False


def test_preexecution_blindness_is_preserved() -> None:
    d = _load()

    assert (
        d["direction_outcomes_inspected_by_this_artifact"]
        is False
    )

    assert d["production_forward_returns_materialized"] is False
    assert d["annual_effects_computed"] is False
    assert d["sign_flip_computed"] is False
    assert d["bh_computed"] is False

    assert not RESULT.exists()
    assert not HISTORICAL_RESULT.exists()


def test_authorization_cannot_reuse_prior_execution_identity() -> None:
    d = _load()

    assert (
        d["prior_execution_identity"]
        == "sha256:84534963daa1161f98987428b3fd8a7f317483ff13b608ca452b04b2f31774c0"
    )

    assert (
        d["authorized_execution_identity"]
        == "sha256:cb7e031efe26a8b8dc5a5b99e4deadd153660beaec0357ab6a5026df14f95e51"
    )

    assert (
        d["prior_execution_identity"]
        != d["authorized_execution_identity"]
    )


def test_terminal_disposition() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "CORRECTED_DIRECTION_DISCOVERY_PRODUCTION_EXECUTION_AUTHORIZED_EXACTLY_ONE_INVOCATION_OUTCOMES_NOT_YET_INSPECTED"
    )
