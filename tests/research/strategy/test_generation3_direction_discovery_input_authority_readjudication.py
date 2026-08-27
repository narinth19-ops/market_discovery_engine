from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "97-generation-3-direction-discovery-input-authority-readjudication.json"
)
RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("direction_discovery_input_authority_readjudication_identity")
    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_lineage() -> None:
    d = _load()
    assert d["direction_discovery_input_authority_readjudication_identity"] == _identity(d)
    assert d["source_runtime_input_preflight_identity"] == (
        "sha256:76ab61319f08ef77fe65c896c0b04db13bef39c690cf41db511a1d74874b2e42"
    )
    assert d["source_historical_direction_discovery_protocol_identity"] == (
        "sha256:11626f76ba05eb2510c03de767da0bc93f5fa5255f70c95771ad13da3538f3db"
    )


def test_raw_price_authority_is_byte_bound() -> None:
    d = _load()
    items = d["raw_price_partitions"]
    assert [item["year"] for item in items] == list(range(2016, 2026))
    for item in items:
        path = Path(item["path"])
        assert path.exists()
        assert item["sha256"] == "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
    assert d["canonical_price_column"] == "close"
    assert d["raw_price_can_reconstruct_m95_formula_after_horizon_freeze"] is True
    assert d["cached_triple_barrier_outcome_value_admissible"] is False


def test_2015_is_prior_state_only_and_not_a_fold() -> None:
    d = _load()
    calibration = d["regime_calibration_authority"]
    path = Path(calibration["partition_path"])
    assert calibration["partition_year"] == 2015
    assert calibration["partition_sha256"] == (
        "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
    )
    assert calibration["scientific_role"] == "CALIBRATION_PRIOR_STATE_ONLY"
    assert calibration["direction_fold"] is False
    assert calibration["outcome_value_read_allowed"] is False
    assert calibration["direction_sign_inference_allowed"] is False
    assert calibration["p_value_participation_allowed"] is False
    assert d["direction_discovery_years"] == list(range(2016, 2026))


def test_pattern_materialization_separates_features_from_prices() -> None:
    d = _load()
    materialization = d["pattern_materialization_authority"]
    assert materialization["family_size"] == 11
    assert len(materialization["records"]) == 11
    assert materialization["predicate_source"] == "YEARLY_OBSERVATION_CACHE_FEATURE_COLUMNS"
    assert materialization["outcome_price_source"] == "BYTE_BOUND_RAW_XAUUSD_M1_YEARLY_FILES"
    assert materialization["predicate_operator"] == "EXACT_EQUALITY_CONJUNCTION"
    assert materialization["generation1_common_atr_regime_inherited"] is False
    assert all(record["predicates"] for record in materialization["records"])


def test_horizon_remains_unresolved_and_execution_closed() -> None:
    d = _load()
    horizon = d["forward_return_horizon_authority"]
    assert horizon["status"] == "UNRESOLVED"
    assert horizon["selected_horizon"] is None
    assert horizon["generation1_ten_bar_reference_is_authority"] is False
    assert horizon["triple_barrier_timeout_is_same_scientific_quantity"] is False
    assert horizon["implementation_default_is_authority"] is False
    assert horizon["multiple_horizon_trial_allowed"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["terminal_disposition"] == (
        "DIRECTION_DISCOVERY_INPUT_AUTHORITIES_PARTIALLY_RESOLVED_"
        "FORWARD_RETURN_HORIZON_AUTHORITY_REQUIRED"
    )


def test_result_independence_is_preserved() -> None:
    d = _load()
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["annual_conditional_effects_computed"] is False
    assert d["sign_flip_p_values_computed"] is False
    assert d["bh_correction_computed"] is False
    assert d["historical_strategy_pnl_computed"] is False
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["generation3_historical_result_count"] == 0
    assert not RESULT.exists()
