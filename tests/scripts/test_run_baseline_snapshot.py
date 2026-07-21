from __future__ import annotations

from pathlib import Path

import pandas as pd


def test_run_baseline_snapshot_generates_json(
    tmp_path: Path,
):

    from scripts.run_baseline_snapshot import (
        run,
    )

    output_path = (
        tmp_path
        / "baseline_snapshot.json"
    )

    snapshot = run(
        edge_registry_path=Path(
            "results/validated_edge_registry.csv"
        ),
        property_registry_path=Path(
            "results/validated_market_properties_registry.csv"
        ),
        output_path=output_path,
    )

    assert output_path.exists()

    assert snapshot.dataset == "XAUUSD"
    expected_edge_count = len(
        pd.read_csv(
            "results/validated_edge_registry.csv"
        )
    )

    expected_property_count = len(
        pd.read_csv(
            "results/validated_market_properties_registry.csv"
        )
    )

    assert (
        snapshot.validated_edge_count
        == expected_edge_count
    )
    assert (
        snapshot.market_property_count
        == expected_property_count
    )
