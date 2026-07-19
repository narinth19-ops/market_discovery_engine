from __future__ import annotations


def test_baseline_snapshot_builder_creates_snapshot():

    from src.research.artifacts.baseline_snapshot_builder import (
        BaselineSnapshotBuilder,
    )

    snapshot = (
        BaselineSnapshotBuilder()
        .build(
            dataset="XAUUSD",
            coverage="2015-2026",
            validated_edge_count=34,
            market_property_count=5,
            quality_status="ACCEPTED",
            git_commit="3ed9205",
        )
    )

    assert snapshot.dataset == "XAUUSD"
    assert snapshot.validated_edge_count == 34
    assert snapshot.quality_status == "ACCEPTED"
