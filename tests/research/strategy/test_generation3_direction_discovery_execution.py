from __future__ import annotations

import json

import pandas as pd
import pytest

from src.research.strategy.generation3_direction_discovery_execution import (
    DirectionDiscoveryExecution,
    materialize_one_shot,
    verify_result,
)


def _observation(timestamp: str) -> pd.DataFrame:
    return pd.DataFrame({
        "timestamp": pd.to_datetime([timestamp]),
        "atr": [1.0],
        "range_compression_ratio_20": [1.0],
        "parkinson_volatility_20": [1.0],
        "breakout_strength_bucket": ["Q1"],
        "pdh_distance_bucket": ["below"],
        "session": ["asia"],
    })


def test_execution_builds_reproducible_complete_family_without_strategy_semantics(tmp_path) -> None:
    observations = {2015: _observation("2015-01-02 00:00")}
    price_frames = []
    for year in range(2016, 2026):
        start = pd.Timestamp(f"{year}-01-02 00:00")
        observations[year] = _observation(str(start))
        price_frames.append(pd.DataFrame({
            "timestamp": pd.date_range(start, periods=11, freq="min"),
            "close": [100.0] * 10 + [101.0],
        }))
    registry = [
        {"generation3_candidate_id": f"G3_DESIGN_{i:02d}_V1", "canonical_pattern": "breakout_strength_bucket=Q1"}
        for i in range(1, 12)
    ]
    payload = DirectionDiscoveryExecution().execute(
        observations_by_year=observations,
        raw_prices=pd.concat(price_frames, ignore_index=True),
        registry_records=registry,
        protocol_identities={"m95": "x", "m97": "y", "m103": "z"},
        raw_input_identities=[],
        runtime_implementation_identities={"runtime": "sha256:test"},
        execution_timestamp="2030-01-01T00:00:00+00:00",
    )
    verify_result(payload)
    assert len(payload["hypotheses"]) == 11
    assert {row["direction_disposition"] for row in payload["hypotheses"]} == {"LONG"}
    destination = tmp_path / "result.json"
    materialize_one_shot(payload, destination)
    assert json.loads(destination.read_text()) == payload
    with pytest.raises(FileExistsError):
        materialize_one_shot(payload, destination)


def test_verifier_rejects_mutated_result() -> None:
    with pytest.raises(ValueError, match="identity mismatch"):
        verify_result({"direction_discovery_result_identity": "sha256:wrong", "hypotheses": [None] * 11})
