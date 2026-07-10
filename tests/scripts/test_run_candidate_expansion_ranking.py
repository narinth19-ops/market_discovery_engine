from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_candidate_expansion_ranking as runner


def test_run_generates_candidate_expansion_ranking(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "candidate_expansion_walk_forward.csv"
    )

    output_path = (
        tmp_path
        / "candidate_expansion_ranking.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                "session=asia",
                "session=asia",
                "session=london",
                "session=london",
            ],
            "test_year": [
                2020,
                2021,
                2020,
                2021,
            ],
            "profit_factor": [
                1.50,
                1.30,
                0.90,
                1.10,
            ],
            "mean_r": [
                0.20,
                0.15,
                -0.05,
                0.05,
            ],
            "count": [
                120,
                130,
                100,
                110,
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

    assert result["candidate"].tolist() == [
        "session=asia",
        "session=london",
    ]

    assert result.columns.tolist() == [
        "candidate",
        "years_tested",
        "total_trades",
        "mean_profit_factor",
        "median_profit_factor",
        "mean_r",
        "profitable_years",
        "consistency",
        "robustness_score",
    ]
