from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_cluster_analysis as runner


def test_run_generates_refinement_cluster_analysis(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "validated_refinement_registry.csv"
    )

    output_path = (
        tmp_path
        / "refinement_cluster_analysis.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
                ),
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
                    "__session=Asia"
                ),
            ],
            "base_candidate": [
                "atr_regime=high",
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
                ),
            ],
            "return_gain": [
                0.01,
                0.02,
            ],
            "incremental_edge_score": [
                0.02,
                0.03,
            ],
            "expansion_stability_score": [
                0.9,
                1.0,
            ],
            "hierarchy_classification": [
                "surviving_refinement",
                "surviving_refinement",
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

    assert {
        "cluster_id",
        "added_dimension",
        "added_value",
        "member_count",
    }.issubset(
        result.columns
    )

    assert len(result) == 2

    assert set(
        result["added_dimension"]
    ) == {
        "breakout_strength_bucket",
        "session",
    }
