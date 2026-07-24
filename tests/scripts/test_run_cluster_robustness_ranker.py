from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_cluster_robustness_ranker as runner


def test_run_generates_cluster_robustness_ranking(
    tmp_path: Path,
) -> None:

    input_path = (
        tmp_path
        / "canonical_edge_map_summary.csv"
    )

    output_path = (
        tmp_path
        / "cluster_robustness_ranking.csv"
    )

    pd.DataFrame(
        {
            "cluster_id": [
                "CLUSTER_0001",
            ],
            "cluster_representative": [
                "breakout_strength_bucket=Q3",
            ],
            "family_id": [
                "FAMILY_0001",
            ],
            "mean_yearly_r": [
                0.03,
            ],
            "positive_year_ratio": [
                1.0,
            ],
            "worst_year_r": [
                -0.01,
            ],
            "expansion_stability_score": [
                1.0,
            ],
            "mean_posterior_confidence": [
                0.4,
            ],
            "mean_posterior_lift": [
                3.0,
            ],
            "mean_support_reliability": [
                0.8,
            ],
            "jaccard_similarity": [
                0.5,
            ],
            "mean_profit_factor": [
                1.05,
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
        "cluster_id",
    ] == "CLUSTER_0001"
