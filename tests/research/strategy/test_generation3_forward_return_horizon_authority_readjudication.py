from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "98-generation-3-forward-return-horizon-authority-readjudication.json"
)
RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("forward_return_horizon_authority_readjudication_identity")
    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_lineage() -> None:
    d = _load()
    assert d["forward_return_horizon_authority_readjudication_identity"] == _identity(d)
    assert d["source_input_authority_readjudication_identity"] == (
        "sha256:c2e5ddf97defb566fcbce6f5dbfb0da1d3b6b6f5cb99b73bb690c85ef658e337"
    )
    assert d["source_historical_direction_discovery_protocol_identity"] == (
        "sha256:11626f76ba05eb2510c03de767da0bc93f5fa5255f70c95771ad13da3538f3db"
    )


def test_every_candidate_source_is_classified_and_none_is_admissible() -> None:
    d = _load()
    sources = d["candidate_authority_sources"]
    allowed = {
        "ADMISSIBLE_PREEXISTING_SCIENTIFIC_AUTHORITY",
        "HISTORICAL_REFERENCE_ONLY",
        "IMPLEMENTATION_MECHANISM_ONLY",
        "NOT_RELEVANT",
    }
    assert sources
    assert {item["classification"] for item in sources} <= allowed
    assert not any(
        item["classification"] == "ADMISSIBLE_PREEXISTING_SCIENTIFIC_AUTHORITY"
        for item in sources
    )
    for item in sources:
        path = Path(item["path"])
        assert path.exists()
        assert item["sha256"] == "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def test_horizon_semantics_are_not_substituted() -> None:
    d = _load()
    semantics = d["horizon_semantic_separation"]
    assert semantics["forward_return_measurement_horizon"]["status"] == "UNRESOLVED"
    assert semantics["trade_timeout_maximum_holding_horizon"]["substitution_allowed"] is False
    assert semantics["triple_barrier_horizon"]["substitution_allowed"] is False
    assert semantics["atr_lookback"]["substitution_allowed"] is False
    assert semantics["feature_lookbacks"]["substitution_allowed"] is False
    assert semantics["walk_forward_fold_length"]["substitution_allowed"] is False


def test_no_unique_horizon_exists_and_fallbacks_are_classified() -> None:
    d = _load()
    assert d["admissible_preexisting_authority_count"] == 0
    assert d["unique_forward_return_horizon_exists"] is False
    assert d["selected_forward_return_horizon"] is None
    assert d["selected_forward_return_horizon_unit"] is None
    assert d["authority_status"] == "NOT_AVAILABLE"
    assert d["future_admissible_authority_classes"] == [
        "EXTERNAL_DOMAIN_MEASUREMENT_HORIZON_AUTHORITY",
        "GENERATION3_NATIVE_MECHANISTIC_HORIZON_AUTHORITY",
        "EXPLICIT_EX_ANTE_OWNER_MEASUREMENT_POLICY",
    ]
    assert d["owner_measurement_policy_is_last_resort"] is True
    assert d["owner_value_requested_by_this_artifact"] is False


def test_result_independence_and_terminal_disposition() -> None:
    d = _load()
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["forward_return_outcomes_materialized"] is False
    assert d["annual_conditional_effects_computed"] is False
    assert d["sign_flip_test_executed"] is False
    assert d["bh_correction_executed"] is False
    assert d["historical_strategy_pnl_computed"] is False
    assert d["direction_selected"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["generation3_historical_result_count"] == 0
    assert not RESULT.exists()
    assert d["terminal_disposition"] == (
        "FORWARD_RETURN_HORIZON_AUTHORITY_NOT_AVAILABLE_FAIL_CLOSED"
    )
