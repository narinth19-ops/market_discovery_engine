from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_family_robustness_ranking as runner


def test_run_generates_refinement_family_robustness_ranking(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "refinement_family_robustness.csv"
    )

    output_path = (
        tmp_path
        / "refinement_family_robustness_ranking.csv"
    )

    pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
            ],
            "added_dimension": [
                "x",
            ],
            "added_value": [
                "1",
            ],
            "mean_yearly_r": [
                0.05,
            ],
            "positive_year_ratio": [
                1.0,
            ],
            "worst_year_r": [
                -0.01,
            ],
            "mean_profit_factor": [
                1.1,
            ],
            "mean_trades_per_year": [
                1000,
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
    assert result.loc[0, "family_rank"] == 1
