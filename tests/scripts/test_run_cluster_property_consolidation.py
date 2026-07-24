from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_cluster_property_consolidation as runner


def test_run_generates_cluster_property_consolidation(
    tmp_path: Path,
) -> None:

    input_path = (
        tmp_path
        / "canonical_edge_map_summary.csv"
    )

    output_path = (
        tmp_path
        / "cluster_property_consolidation.csv"
    )

    pd.DataFrame(
        {
            "cluster_id": [
                "CLUSTER_0001",
            ],
            "cluster_rank": [
                1,
            ],
            "cluster_representative": [
                "breakout_strength_bucket=Q3",
            ],
            "family_id": [
                "FAMILY_0001",
            ],
            "added_dimension": [
                "breakout_strength_bucket",
            ],
            "added_value": [
                "Q3",
            ],
            "mean_yearly_r": [
                0.03,
            ],
            "positive_year_ratio": [
                1.0,
            ],
            "mean_profit_factor": [
                1.05,
            ],
            "expansion_stability_score": [
                1.0,
            ],
            "mean_posterior_lift": [
                3.0,
            ],
            "mean_support_reliability": [
                0.8,
            ],
        }
    ).to_csv(
        input_path,
        index=False,
    )

    result = runner.run(
        input_path=input_path,
        output_path=output_path,
    )

    assert output_path.exists()

    written = pd.read_csv(
        output_path
    )

    pd.testing.assert_frame_equal(
        result,
        written,
        check_dtype=False,
    )

    assert len(result) == 1
    assert result.loc[
        0,
        "property",
    ] == "breakout_strength_bucket"
