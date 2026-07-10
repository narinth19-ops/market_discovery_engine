from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_candidate_expansion_stability_report as runner


def test_run_generates_candidate_expansion_stability_report(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "candidate_expansion_walk_forward.csv"
    )

    output_path = (
        tmp_path
        / "candidate_expansion_stability.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                "session=asia",
                "session=asia",
            ],
            "train_start_year": [
                2018,
                2019,
            ],
            "train_end_year": [
                2019,
                2020,
            ],
            "test_year": [
                2020,
                2021,
            ],
            "mean_r": [
                0.20,
                0.25,
            ],
            "count": [
                120,
                140,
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
