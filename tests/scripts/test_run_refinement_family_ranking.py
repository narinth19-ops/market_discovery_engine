from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_family_ranking as runner


def test_run_generates_refinement_family_ranking(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "refinement_family_hierarchy.csv"
    )

    output_path = (
        tmp_path
        / "refinement_family_ranking.csv"
    )

    pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0002",
            ],
            "added_dimension": [
                "breakout_strength_bucket",
                "parkinson_volatility_regime",
            ],
            "added_value": [
                "Q3",
                "high",
            ],
            "return_gain": [
                0.01,
                0.02,
            ],
            "incremental_edge_score": [
                0.03,
                0.02,
            ],
            "expansion_stability_score": [
                0.9,
                0.8,
            ],
            "hierarchy_depth": [
                1,
                1,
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

    assert "family_rank" in result.columns
    assert len(result) == 2
