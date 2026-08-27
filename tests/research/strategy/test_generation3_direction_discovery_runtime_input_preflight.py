from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "96-generation-3-direction-discovery-runtime-input-preflight.json"
)
RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(payload: dict[str, object]) -> str:
    material = dict(payload)
    material.pop("direction_discovery_runtime_input_preflight_identity")
    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_lineage_are_frozen() -> None:
    d = _load()
    assert d["direction_discovery_runtime_input_preflight_identity"] == _identity(d)
    assert d["source_historical_direction_discovery_protocol_identity"] == (
        "sha256:11626f76ba05eb2510c03de767da0bc93f5fa5255f70c95771ad13da3538f3db"
    )
    assert d["generation3_family_identity"] == (
        "sha256:17c97d579a9893cc5de86a073fd93d24dcd0dbc6150b9acbf14b3adb5be5721a"
    )
    assert d["generation3_family_size"] == 11


def test_exact_discovery_partition_inventory_is_frozen() -> None:
    d = _load()
    partitions = d["candidate_direction_discovery_observation_partitions"]
    assert [item["year"] for item in partitions] == list(range(2016, 2026))
    for item in partitions:
        path = Path(item["path"])
        assert path.exists()
        assert item["sha256"] == "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def test_preflight_fails_closed_on_outcome_semantic_mismatch() -> None:
    d = _load()
    assert d["cached_outcome_semantics"] == "TRIPLE_BARRIER_R_MULTIPLE"
    assert d["required_outcome_semantics"] == "FORWARD_RETURN"
    assert d["cached_outcome_value_usable_for_m95"] is False
    assert d["entry_close_available_in_candidate_partitions"] is False
    assert d["future_close_available_in_candidate_partitions"] is False
    assert d["raw_market_data_authority_required"] is True
    assert d["forward_return_horizon_authority_required"] is True


def test_preflight_fails_closed_on_missing_regime_calibration_authority() -> None:
    d = _load()
    assert d["regime_materialization_requires_prior_state"] is True
    assert d["candidate_prior_state_partition"] == (
        "data/cache/observations/observations_2015.parquet"
    )
    assert d["prior_state_partition_authorized_by_m95"] is False
    assert d["regime_calibration_authority_required"] is True


def test_no_execution_or_result_inspection_occurred() -> None:
    d = _load()
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["generation3_historical_result_count"] == 0
    assert not RESULT.exists()
    assert d["terminal_disposition"] == (
        "DIRECTION_DISCOVERY_RUNTIME_INPUT_PREFLIGHT_BLOCKED_"
        "MISSING_FORWARD_RETURN_AND_REGIME_CALIBRATION_AUTHORITIES"
    )
