from __future__ import annotations


def test_baseline_snapshot_contains_frozen_baseline_metadata():

    from src.research.artifacts.baseline_snapshot import (
        BaselineSnapshot,
    )

    snapshot = BaselineSnapshot(
        dataset="XAUUSD",
        coverage="2015-2026",
        validated_edge_count=34,
        market_property_count=5,
        quality_status="ACCEPTED",
        git_commit="4e70d12",
    )

    data = snapshot.to_dict()

    assert data["dataset"] == "XAUUSD"
    assert data["validated_edge_count"] == 34
    assert data["quality_status"] == "ACCEPTED"
